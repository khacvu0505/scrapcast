import type { NextConfig } from "next";

// Static export for GitHub Pages. The site lives under /scrapcast there (PAGES_BASE_PATH is set
// by the GitHub workflow); locally it runs at the root.
// cacheComponents / partialPrefetching are not supported with output: "export" (Next.js docs),
// so the scaffold's defaults are removed.
const nextConfig: NextConfig = {
  output: "export",
  basePath: process.env.PAGES_BASE_PATH || "",
  trailingSlash: true, // /item/nhom/ -> item/nhom/index.html, which GitHub Pages serves directly
  images: { unoptimized: true },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
