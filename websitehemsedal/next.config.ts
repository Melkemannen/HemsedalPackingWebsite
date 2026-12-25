import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  /* config options here */
  cacheComponents: true,
  partialPrefetching: true,
  reactCompiler: true,
  // Set by `next upgrade --agent=security` (2026-12-25): security upgrade 16.4.3 → 16.5.3
  experimental: {
    agentUpgrade: "security",
  },
};

export default nextConfig;
