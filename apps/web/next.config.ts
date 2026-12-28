import type { NextConfig } from 'next'

const nextConfig: NextConfig = {
  transpilePackages: ['@superpath/ui'],
  poweredByHeader: false,
  turbopack: {
    rules: {
      // The loader itself skips files outside src/.
      '*.{ts,tsx}': {
        condition: { not: 'foreign' },
        loaders: ['./auto-import-loader.mjs'],
      },
    },
  },
}

export default nextConfig
