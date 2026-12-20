import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

// Forward /bank-a/... to the bank on port 8000, removing the prefix
const backend = (port, prefix) => ({
  target: `http://localhost:${port}`,
  rewrite: (path) => path.slice(prefix.length),
});

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    allowedHosts: [".trycloudflare.com"],
    proxy: {
      "/bank-a": backend(8000, "/bank-a"),
      "/bank-b": backend(8002, "/bank-b"),
      "/switch": backend(8001, "/switch"),
      "/ai": backend(8003, "/ai"),
    },
  },
});