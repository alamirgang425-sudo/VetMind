// Server-side AI triage proxy (Vercel Function).
// The OpenAI key is read ONLY from the OPENAI_API_KEY environment variable on the server.
// It never reaches the browser and must never be committed to the repository.

const ANIMALS = { sigir: "Sigir / qoramol", qoy: "Qo‘y", echki: "Echki", ot: "Ot", parranda: "Parranda", boshqa: "Boshqa" };
const LEVELS = ["urgent", "today", "watch"];
const MAX_IMAGE_CHARS = 3_000_000; // ≈ 2.2 MB JPEG as base64, below the 4.5 MB request limit
const IMAGE_RE = /^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$/;

const SYSTEM = `Sen O‘zbekistondagi chorvadorlar uchun veterinariya triaj yordamchisisan.
Tashxis qo‘yma, dori nomi yoki dozasini aytma — qarorni faqat veterinar qiladi.
Faqat JSON qaytar, o‘zbek tilida (lotin yozuvida):
{"level":"urgent"|"today"|"watch","summary":"1-2 jumla: nima uchun shu daraja","steps":["veterinar kelguncha xavfsiz 3-4 qadam"],"ask":["veterinar so‘rashi mumkin bo‘lgan 2-3 savol"],"contagious":true|false}
"urgent" — hayot xavfi yoki tez tarqaladigan kasallik belgisi; "today" — bugun ko‘rik kerak; "watch" — kuzatish mumkin.`;

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });

const strList = (v, max, len) => (Array.isArray(v) ? v : []).filter((x) => typeof x === "string").slice(0, max).map((x) => x.slice(0, len));

export function sanitize(r) {
  return {
    level: LEVELS.includes(r?.level) ? r.level : "today",
    summary: typeof r?.summary === "string" ? r.summary.slice(0, 600) : "",
    steps: strList(r?.steps, 5, 300),
    ask: strList(r?.ask, 4, 200),
    contagious: r?.contagious === true,
  };
}

export async function POST(request) {
  const key = process.env.OPENAI_API_KEY;
  if (!key) return json({ error: "AI sozlanmagan: serverda OPENAI_API_KEY o‘rnatilmagan" }, 503);

  // Only accept calls from this site's own pages.
  const origin = request.headers.get("origin");
  const host = request.headers.get("x-forwarded-host") || request.headers.get("host");
  try {
    if (origin && new URL(origin).host !== host) return json({ error: "Ruxsat yo‘q" }, 403);
  } catch {
    return json({ error: "Ruxsat yo‘q" }, 403);
  }

  let body;
  try {
    body = await request.json();
  } catch {
    return json({ error: "Noto‘g‘ri so‘rov" }, 400);
  }

  const animal = ANIMALS[body?.animal] || ANIMALS.boshqa;
  const count = Math.min(10000, Math.max(1, parseInt(body?.count, 10) || 1));
  const symptoms = strList(body?.symptoms, 12, 40);
  const note = typeof body?.note === "string" ? body.note.slice(0, 1000) : "";
  const image = typeof body?.image === "string" && body.image.length <= MAX_IMAGE_CHARS && IMAGE_RE.test(body.image) ? body.image : null;

  const content = [{
    type: "text",
    text: `Hayvon: ${animal}, soni: ${count}. Alomatlar: ${symptoms.join(", ") || "ko‘rsatilmagan"}. Chorvador izohi: ${note || "yo‘q"}.${image ? " Rasm ilova qilingan, uni ham hisobga ol." : ""}`,
  }];
  if (image) content.push({ type: "image_url", image_url: { url: image } });

  let res;
  try {
    res = await fetch("https://api.openai.com/v1/chat/completions", {
      method: "POST",
      headers: { authorization: `Bearer ${key}`, "content-type": "application/json" },
      body: JSON.stringify({
        model: process.env.OPENAI_MODEL || "gpt-4o-mini",
        response_format: { type: "json_object" },
        temperature: 0.2,
        max_tokens: 600,
        messages: [{ role: "system", content: SYSTEM }, { role: "user", content }],
      }),
      signal: AbortSignal.timeout(30000),
    });
  } catch {
    return json({ error: "AI xizmatiga ulanib bo‘lmadi" }, 502);
  }
  if (!res.ok) {
    // Log only OpenAI's error code/type (e.g. insufficient_quota, invalid_api_key) — never the key or the request body.
    let code = "";
    try { const e = (await res.json())?.error; code = String(e?.code || e?.type || "").slice(0, 60); } catch {}
    console.error("openai_error", res.status, code);
    const msg =
      code === "insufficient_quota" || code === "credit_balance_exhausted" ? "AI vaqtincha ishlamayapti: OpenAI hisobida mablag‘ tugagan" :
      res.status === 401 ? "AI vaqtincha ishlamayapti: OpenAI kaliti noto‘g‘ri" :
      res.status === 404 ? "AI vaqtincha ishlamayapti: tanlangan model mavjud emas" :
      res.status === 429 ? "AI hozir band, birozdan keyin urinib ko‘ring" : "AI xizmati javob bermadi";
    return json({ error: msg }, 502);
  }

  try {
    const data = await res.json();
    return json(sanitize(JSON.parse(data.choices[0].message.content)));
  } catch {
    return json({ error: "AI javobini o‘qib bo‘lmadi" }, 502);
  }
}
