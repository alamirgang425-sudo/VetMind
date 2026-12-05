// VetMind Telegram bridge (Supabase Edge Function, deployed with verify_jwt = false).
//   POST /telegram/login/start   -> one-time code + bot link (the caller's anonymous session, if any, is kept)
//   GET  /telegram/login/status  -> once confirmed in Telegram, a one-time token the app exchanges for a session
//   POST /telegram/webhook       -> Telegram updates (/start <code>, /start, /stop)
//   POST /telegram/notify        -> database triggers: new requests, status changes, orders, vet verification
//   POST /telegram/setup         -> registers the webhook with Telegram (needs the notify secret)
import { createClient } from "npm:@supabase/supabase-js@2.45.4";

const SB_URL = Deno.env.get("SUPABASE_URL")!;
const SB_SERVICE = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
// The bot token is an Edge Function secret; any of these names works.
const TOKEN_NAMES = ["TG_BOT_TOKEN", "TELEGRAM_TOKEN", "TELEGRAM_BOT_TOKEN", "telegram_token"];
const botToken = () => {
  for (const n of TOKEN_NAMES) {
    const v = (Deno.env.get(n) ?? "").trim();
    if (v) return v;
  }
  return "";
};
const APP_URL = (Deno.env.get("APP_URL") ?? "https://vetmind-mu.vercel.app").replace(/\/$/, "");
const EMAIL_DOMAIN = "tg.vetmind.uz";
const CODE_TTL_MS = 10 * 60 * 1000;

const sb = createClient(SB_URL, SB_SERVICE, { auth: { persistSession: false, autoRefreshToken: false } });

// Shared secrets live in public.app_settings (service role only), next to the database trigger that uses them.
let WEBHOOK_SECRET = "";
let NOTIFY_SECRET = "";
let settingsAt = 0;
async function loadSettings() {
  if (Date.now() - settingsAt < 5 * 60 * 1000 && NOTIFY_SECRET) return;
  const { data } = await sb.from("app_settings").select("key, value").in("key", ["notify_secret", "webhook_secret"]);
  for (const r of data ?? []) {
    if (r.key === "notify_secret") NOTIFY_SECRET = r.value;
    if (r.key === "webhook_secret") WEBHOOK_SECRET = r.value;
  }
  settingsAt = Date.now();
}

const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, content-type, apikey, x-client-info",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
};
const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { ...CORS, "Content-Type": "application/json" } });

// ---------- Telegram API ----------
async function tg(method: string, payload: Record<string, unknown>) {
  const token = botToken();
  if (!token) return null;
  const r = await fetch(`https://api.telegram.org/bot${token}/${method}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return r.json().catch(() => null);
}
let botName: string | null = null;
async function botUsername() {
  if (botName) return botName;
  const me = await tg("getMe", {});
  botName = me?.result?.username ?? null;
  return botName;
}
const esc = (s: unknown) => String(s ?? "").replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]!));
const button = (text: string, path: string) => ({ inline_keyboard: [[{ text, url: APP_URL + path }]] });
async function send(chatId: number, html: string, markup?: unknown) {
  return tg("sendMessage", { chat_id: chatId, text: html, parse_mode: "HTML", disable_web_page_preview: true, reply_markup: markup });
}
async function chatsFor(userIds: string[]) {
  if (!userIds.length) return [] as { user_id: string; chat_id: number }[];
  const { data } = await sb.from("tg_links").select("user_id, chat_id").in("user_id", userIds).eq("notify", true);
  return data ?? [];
}
async function notifyUsers(userIds: string[], html: string, markup?: unknown) {
  const chats = await chatsFor(userIds);
  await Promise.all(chats.map((c) => send(c.chat_id, html, markup)));
  return chats.length;
}

// ---------- Sign-in ----------
const randomCode = () => {
  const b = new Uint8Array(18);
  crypto.getRandomValues(b);
  return btoa(String.fromCharCode(...b)).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
};

async function loginStart(req: Request) {
  if (!botToken()) return json({ error: "bot_not_configured" }, 503);
  let anon: string | null = null;
  const auth = req.headers.get("authorization") ?? "";
  const jwt = auth.startsWith("Bearer ") ? auth.slice(7) : "";
  if (jwt) {
    const { data } = await sb.auth.getUser(jwt);
    if (data?.user) anon = data.user.id;
  }
  const nonce = randomCode();
  const { error } = await sb.from("tg_logins").insert({ nonce, anon_user: anon });
  if (error) return json({ error: "store_failed" }, 500);
  const name = await botUsername();
  if (!name) return json({ error: "bot_unreachable" }, 503);
  return json({ nonce, url: `https://t.me/${name}?start=${nonce}`, bot: name });
}

async function loginStatus(url: URL) {
  const nonce = url.searchParams.get("nonce") ?? "";
  const { data: row } = await sb.from("tg_logins").select("*").eq("nonce", nonce).maybeSingle();
  if (!row) return json({ status: "unknown" }, 404);
  if (Date.now() - new Date(row.created_at).getTime() > CODE_TTL_MS && row.status === "pending") return json({ status: "expired" });
  if (row.status !== "confirmed") return json({ status: row.status });
  // One use only: claim the row before minting the token.
  const { data: claimed } = await sb.from("tg_logins").update({ status: "used" }).eq("nonce", nonce).eq("status", "confirmed").select("user_id").maybeSingle();
  if (!claimed) return json({ status: "used" });
  const { data: u } = await sb.auth.admin.getUserById(claimed.user_id);
  const email = u?.user?.email;
  if (!email) return json({ status: "error" }, 500);
  const { data: link, error } = await sb.auth.admin.generateLink({ type: "magiclink", email });
  if (error || !link?.properties?.hashed_token) return json({ status: "error" }, 500);
  return json({ status: "ok", token_hash: link.properties.hashed_token, same_user: claimed.user_id === row.anon_user });
}

async function confirmLogin(nonce: string, from: { id: number; username?: string; first_name?: string }, chatId: number) {
  const { data: row } = await sb.from("tg_logins").select("*").eq("nonce", nonce).maybeSingle();
  if (!row || row.status !== "pending" || Date.now() - new Date(row.created_at).getTime() > CODE_TTL_MS) {
    await send(chatId, "Bu kirish havolasi eskirgan. Ilovada <b>Telegram orqali kirish</b> tugmasini qayta bosing.", button("Ilovani ochish", "/"));
    return;
  }
  const email = `tg${from.id}@${EMAIL_DOMAIN}`;
  const { data: existing } = await sb.from("tg_links").select("user_id").eq("tg_id", from.id).maybeSingle();
  let uid: string | null = existing?.user_id ?? null;

  if (!uid && row.anon_user) {
    // Keep the profile and requests made on this phone before signing in.
    const { data: taken } = await sb.from("tg_links").select("user_id").eq("user_id", row.anon_user).maybeSingle();
    if (!taken) {
      const { error } = await sb.auth.admin.updateUserById(row.anon_user, { email, email_confirm: true });
      if (!error) uid = row.anon_user;
    }
  }
  if (!uid) {
    const { data: created, error } = await sb.auth.admin.createUser({ email, email_confirm: true, user_metadata: { tg_id: from.id } });
    if (error || !created?.user) {
      await send(chatId, "Kirishda xatolik bo‘ldi. Birozdan keyin qayta urinib ko‘ring.");
      return;
    }
    uid = created.user.id;
  }
  await sb.from("tg_links").upsert({ user_id: uid, tg_id: from.id, chat_id: chatId, username: from.username ?? null, first_name: from.first_name ?? null }, { onConflict: "user_id" });
  await sb.from("tg_logins").update({ status: "confirmed", user_id: uid }).eq("nonce", nonce);
  await send(chatId,
    "<b>VetMind’ga kirdingiz.</b>\nIlovaga qayting — hisobingiz ochilgan bo‘ladi.\n\nYangi arizalar, veterinar yo‘lga chiqqani va dori tayyorligi haqida shu yerga xabar keladi. To‘xtatish: /stop",
    button("Ilovaga qaytish", "/#home"));
}

async function webhook(req: Request) {
  if (!WEBHOOK_SECRET || req.headers.get("x-telegram-bot-api-secret-token") !== WEBHOOK_SECRET) return json({ ok: false }, 401);
  const update = await req.json().catch(() => null);
  const msg = update?.message;
  if (!msg?.text || !msg.from) return json({ ok: true });
  const text: string = msg.text.trim();
  const chatId: number = msg.chat.id;
  if (text.startsWith("/start ")) {
    await confirmLogin(text.slice(7).trim(), msg.from, chatId);
  } else if (text === "/stop") {
    await sb.from("tg_links").update({ notify: false }).eq("tg_id", msg.from.id);
    await send(chatId, "Xabarnomalar o‘chirildi. Qayta yoqish: /on");
  } else if (text === "/on") {
    const { data } = await sb.from("tg_links").update({ notify: true }).eq("tg_id", msg.from.id).select("user_id");
    await send(chatId, data?.length ? "Xabarnomalar yoqildi." : "Avval ilovada <b>Telegram orqali kirish</b> tugmasini bosing.", button("Ilovani ochish", "/"));
  } else {
    await send(chatId,
      "<b>VetMind</b> — chorva salomatligi platformasi.\nHayvon kasal bo‘lsa ariza bering: tumaningizdagi veterinar qabul qiladi, retseptdagi dori qayerda borligini ko‘rasiz.\n\nKirish uchun ilovada <b>Telegram orqali kirish</b> tugmasini bosing.",
      button("Ilovani ochish", "/"));
  }
  return json({ ok: true });
}

// ---------- Notifications ----------
const ANIMAL: Record<string, string> = { sigir: "Sigir / qoramol", qoy: "Qo‘y", echki: "Echki", ot: "Ot", parranda: "Parranda", boshqa: "Boshqa hayvon" };
const LEVEL: Record<string, string> = { urgent: "🔴 Shoshilinch", today: "🟠 Bugun ichida", watch: "🟢 Kuzatish" };
const norm = (s: unknown) => String(s ?? "").trim().toLowerCase().replace(/[‘’ʻ'`]/g, "'");
const money = (n: unknown) => Math.round(Number(n) || 0).toLocaleString("ru-RU").replace(/,/g, " ");

async function admins() {
  const { data } = await sb.from("admins").select("user_id");
  return (data ?? []).map((a) => a.user_id as string);
}

async function notify(req: Request) {
  if (!NOTIFY_SECRET || req.headers.get("x-vm-secret") !== NOTIFY_SECRET) return json({ ok: false }, 401);
  const ev = await req.json().catch(() => null);
  if (!ev?.table || !ev?.id) return json({ ok: false }, 400);
  let sent = 0;

  if (ev.table === "requests") {
    const { data: row } = await sb.from("requests").select("data").eq("id", ev.id).maybeSingle();
    const r = row?.data;
    if (!r) return json({ ok: true, sent });
    if (ev.op === "INSERT") {
      const { data: vets } = await sb.from("vets").select("id, data").eq("data->>region", r.region);
      const ids = (vets ?? [])
        .filter((v) => norm(v.data?.district) === norm(r.district) && v.data?.verified === true && v.data?.online !== false)
        .map((v) => v.id as string);
      const lines = [
        `<b>Yangi ariza</b> · ${esc(r.district)} tumani`,
        `${esc(ANIMAL[r.animal] ?? r.animal)} × ${esc(r.count ?? 1)}`,
        r.symptoms?.length ? `Alomatlar: ${esc(r.symptoms.join(", "))}` : null,
        r.level ? LEVEL[r.level] ?? null : null,
        r.note ? `Izoh: ${esc(String(r.note).slice(0, 200))}` : null,
      ].filter(Boolean);
      sent = await notifyUsers(ids, lines.join("\n"), button("Arizani ochish", "/#inbox"));
    } else if (r.farmerId) {
      const vet = esc(r.vetName ?? "Veterinar");
      const text: Record<string, string> = {
        accepted: `<b>${vet}</b> arizangizni qabul qildi.${r.etaAt ? ` Taxminan ${Math.max(1, Math.round((r.etaAt - Date.now()) / 60000))} daqiqada yetib keladi.` : ""}`,
        onway: `<b>${vet}</b> yo‘lga chiqdi.`,
        arrived: `<b>${vet}</b> yetib keldi.`,
        done: `Ko‘rik yakunlandi.${r.rx?.length ? " Retseptdagi dorilarni ilovada band qilishingiz mumkin." : ""} Veterinarni baholashni unutmang.`,
      };
      if (text[ev.new]) sent = await notifyUsers([r.farmerId], text[ev.new], button("Arizani ko‘rish", "/#myreq"));
    }
  } else if (ev.table === "orders") {
    const { data: row } = await sb.from("orders").select("data").eq("id", ev.id).maybeSingle();
    const o = row?.data;
    if (!o) return json({ ok: true, sent });
    if (ev.op === "INSERT" && o.pharmacyId) {
      const n = (o.items ?? []).reduce((a: number, i: { qty?: number }) => a + (Number(i.qty) || 1), 0);
      sent = await notifyUsers([o.pharmacyId], `<b>Yangi bron</b>: ${n} ta mahsulot, jami ${money(o.total)} so‘m.\nXaridor: ${esc(o.farmerName ?? "chorvador")}`, button("Buyurtmani ochish", "/#orders"));
    } else if (ev.new === "ready" && o.farmerId) {
      sent = await notifyUsers([o.farmerId], `Dorilaringiz tayyor: <b>${esc(o.pharmacyName ?? "dorixona")}</b>. Olib ketishingiz mumkin.`, button("Buyurtmani ko‘rish", "/#myreq"));
    }
  } else if (ev.table === "vets") {
    const { data: row } = await sb.from("vets").select("data").eq("id", ev.id).maybeSingle();
    const v = row?.data;
    if (!v) return json({ ok: true, sent });
    if (ev.op === "INSERT" && v.demo !== true) {
      sent = await notifyUsers(await admins(), `<b>Yangi veterinar tekshiruvni kutmoqda</b>\n${esc(v.name)} · ${esc(v.district)}\nDiplom/litsenziya: ${esc(v.license ?? "—")}`, button("Tekshirish", "/#admin"));
    } else if (ev.new === "true") {
      sent = await notifyUsers([ev.id], "<b>Hisobingiz tasdiqlandi.</b> Endi tumaningizdagi arizalar sizga keladi.", button("Arizalarni ko‘rish", "/#inbox"));
    } else if (v.rejected) {
      sent = await notifyUsers([ev.id], `Hisobingiz hozircha tasdiqlanmadi.${v.rejectNote ? "\nSabab: " + esc(v.rejectNote) : ""}\nMa’lumotlarni to‘g‘rilab, profilda qayta saqlang.`, button("Profilni ochish", "/#profile"));
    }
  }
  return json({ ok: true, sent });
}

async function setup(req: Request) {
  if (!NOTIFY_SECRET || req.headers.get("x-vm-secret") !== NOTIFY_SECRET) return json({ ok: false }, 401);
  const hook = `${SB_URL}/functions/v1/telegram/webhook`;
  const set = await tg("setWebhook", { url: hook, secret_token: WEBHOOK_SECRET, allowed_updates: ["message"], drop_pending_updates: true });
  await tg("setMyCommands", { commands: [{ command: "start", description: "VetMind haqida" }, { command: "stop", description: "Xabarnomalarni o‘chirish" }, { command: "on", description: "Xabarnomalarni yoqish" }] });
  return json({ ok: !!set?.ok, bot: await botUsername(), webhook: set });
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  const url = new URL(req.url);
  const path = url.pathname.replace(/^.*\/telegram/, "") || "/";
  try {
    await loadSettings();
    if (path === "/login/start" && req.method === "POST") return await loginStart(req);
    if (path === "/login/status" && req.method === "GET") return await loginStatus(url);
    if (path === "/webhook" && req.method === "POST") return await webhook(req);
    if (path === "/notify" && req.method === "POST") return await notify(req);
    if (path === "/setup" && req.method === "POST") return await setup(req);
    if (path === "/health") {
      const me = botToken() ? await tg("getMe", {}) : null;
      return json({
        ok: true,
        hasToken: !!botToken(),
        tokenSecrets: Object.keys(Deno.env.toObject()).filter((k) => /tg|telegram/i.test(k)),
        bot: me?.result?.username ?? null,
        telegramError: me && !me.ok ? me.description ?? "error" : null,
      });
    }
    return json({ error: "not_found" }, 404);
  } catch (e) {
    console.error(e);
    return json({ error: "server_error" }, 500);
  }
});
