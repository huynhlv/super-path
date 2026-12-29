import type { NextConfig } from 'next'

const nextConfig: NextConfig = {
  transpilePackages: ['@superpath/ui'],
  poweredByHeader: false,
  experimental: {
    // Statement PDFs may be 5 MB, plus the form data around them.
    serverActions: { bodySizeLimit: '6mb' },
  },
}

export default nextConfig
