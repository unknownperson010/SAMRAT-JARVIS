// Cloudflare Worker entry point for SAMRAT JARVIS Web HUD
export default {
  async fetch(request, env) {
    try {
      // 1. Try to serve static file from dist/
      const response = await env.ASSETS.fetch(request);
      
      // 2. If 404 (SPA Route), serve /index.html
      if (response.status === 404) {
        return await env.ASSETS.fetch(new URL('/index.html', request.url));
      }
      
      return response;
    } catch (e) {
      return new Response("JARVIS System Gateway Error: " + e.message, { status: 500 });
    }
  }
};
