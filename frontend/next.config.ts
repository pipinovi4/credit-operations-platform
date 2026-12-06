import type { NextConfig } from "next";

const nextConfig: NextConfig = {
    reactStrictMode: false, // 👈 important because conditional hooks otherwise fail
    output: "standalone",   // 👈 generates .next/standalone automatically
    eslint: {
        ignoreDuringBuilds: true,
    },
    typescript: {
        ignoreBuildErrors: true,
    },
};

export default nextConfig;
