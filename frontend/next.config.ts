import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  /* config options here */

  // @ts-ignore
  allowedDevOrigins: [
    "localhost:3000",
    "127.0.0.1:3000",
    // Dynamically allow the laptop IP if provided via env
    process.env.NEXT_PUBLIC_API_URL?.replace('http://', '').replace(':8000', ':3000') || ""
  ].filter(Boolean),

  // @ts-ignore
  turbopack: {
    root: '.',
  },

  logging: {
    fetches: {
      fullUrl: true,
    },
  },
};

export default nextConfig;
