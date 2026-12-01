// Public client config for the browser, read from environment variables on the server.
// The Supabase *publishable* key is designed to be public (row-level security protects the data);
// it is still kept out of the repository so each deployment points at its own project.
// `aiEnabled` only tells the page whether AI triage is configured; the OpenAI key itself never leaves the server.
const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });

export function GET() {
  return json({
    supabaseUrl: process.env.SUPABASE_URL || null,
    supabaseKey: process.env.SUPABASE_PUBLISHABLE_KEY || null,
    aiEnabled: Boolean(process.env.OPENAI_API_KEY),
  });
}
