import type { NextConfig } from "next";

// Site 100% estático (pasta out/): hospeda em qualquer servidor ou CDN.
// cacheComponents e partialPrefetching não são suportados com output: "export".
const nextConfig: NextConfig = {
  output: "export",
  trailingSlash: true,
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
