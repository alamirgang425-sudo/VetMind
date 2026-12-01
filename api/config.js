// Public client config for the browser, read from environment variables on the server.
// The Supabase *publishable* key is designed to be public (row-level security protects the data);
// it is still kept out of the repository so each deployment points at its own project.
const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });

export function GET() {
  const supabaseUrl = process.env.SUPABASE_URL;
  const supabaseKey = process.env.SUPABASE_PUBLISHABLE_KEY;
  if (!supabaseUrl || !supabaseKey) return json({ error: "Supabase sozlanmagan" }, 404);
  return json({ supabaseUrl, supabaseKey });
}
