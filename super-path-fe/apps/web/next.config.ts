import type { NextConfig } from 'next'

const nextConfig: NextConfig = {
  // Only the Docker image needs a self-contained server; `next start` cannot run one.
  output: process.env.BUILD_STANDALONE ? 'standalone' : undefined,
  transpilePackages: ['@superpath/ui'],
  poweredByHeader: false,
  experimental: {
    // Statement PDFs may be 5 MB, plus the form data around them.
    serverActions: { bodySizeLimit: '6mb' },
  },
}

export default nextConfig
