import js from '@eslint/js'
import next from '@next/eslint-plugin-next'
import globals from 'globals'
import reactHooks from 'eslint-plugin-react-hooks'
import tseslint from 'typescript-eslint'
import { defineConfig, globalIgnores } from 'eslint/config'

// What each feature may import from other features. Anything else belongs in
// src/components, src/lib or a feature of its own, such as `transactions`.
const FEATURES = {
  admin: ['imports'],
  auth: [],
  calculator: [],
  dashboard: ['auth', 'transactions'],
  imports: ['transactions'],
  transactions: [],
}

const FEATURE_MESSAGE =
  'This feature may not depend on that one. See FEATURES in eslint.config.js.'

const restrictImports = (files, regex, message) => ({
  files,
  rules: { 'no-restricted-imports': ['error', { patterns: [{ regex, message }] }] },
})

export default defineConfig([
  globalIgnores(['.next', 'next-env.d.ts']),
  {
    files: ['**/*.{ts,tsx}'],
    extends: [
      js.configs.recommended,
      tseslint.configs.recommended,
      reactHooks.configs.flat.recommended,
      next.configs['core-web-vitals'],
    ],
    languageOptions: {
      globals: { ...globals.browser, ...globals.node },
    },
  },
  restrictImports(
    ['src/{components,lib,types}/**'],
    '^(?:@|\\.|\\.\\.)/(?:app|features)/',
    'Shared code may not depend on features.',
  ),
  // Until a new feature is added to FEATURES, it may use no other.
  restrictImports(['src/features/**'], '^@/(?:app|features)/', FEATURE_MESSAGE),
  ...Object.entries(FEATURES).map(([name, allowed]) =>
    restrictImports(
      [`src/features/${name}/**`],
      `^@/app/|^@/features/(?!(?:${[name, ...allowed].join('|')})/)|^\\.\\./\\.\\./`,
      FEATURE_MESSAGE,
    ),
  ),
])
