export default {
  async fetch(request) {
    const cors = {
      "Access-Control-Allow-Origin": "*",
      "Access-Control-Allow-Methods": "GET, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type",
      "Access-Control-Max-Age": "86400"
    };
    if (request.method === "OPTIONS") return new Response(null, { headers: cors });
    const incoming = new URL(request.url);
    if (incoming.pathname !== "/horizons") return new Response("Use /horizons?url=<encoded JPL API URL>", { status: 404, headers: cors });
    if (request.method !== "GET") return new Response("GET only", { status: 405, headers: cors });
    const raw = incoming.searchParams.get("url");
    if (!raw) return new Response("Missing url parameter", { status: 400, headers: cors });
    let target;
    try { target = new URL(raw); } catch { return new Response("Invalid URL", { status: 400, headers: cors }); }
    if (target.protocol !== "https:" || target.hostname !== "ssd.jpl.nasa.gov" || target.pathname !== "/api/horizons.api") {
      return new Response("Only the official JPL Horizons API endpoint is allowed", { status: 403, headers: cors });
    }
    try {
      const upstream = await fetch(target.toString(), { headers: { "Accept": "application/json" } });
      const headers = new Headers(cors);
      headers.set("Content-Type", upstream.headers.get("Content-Type") || "application/json; charset=utf-8");
      headers.set("Cache-Control", "no-store");
      return new Response(upstream.body, { status: upstream.status, headers });
    } catch (error) {
      return new Response(JSON.stringify({ error: "Upstream JPL request failed", detail: String(error) }), {
        status: 502, headers: { ...cors, "Content-Type": "application/json" }
      });
    }
  }
};
