import { expect, test } from 'vitest'
import { addImports, parseList } from './auto-import-loader.mjs'

const modules = parseList(`
  const Button: typeof import('ui').Button
  const Card: typeof import('ui').Card
  const useI18n: typeof import('i18n').useI18n
`)

test('used names are imported after the code, keeping directives first', () => {
  const source = `'use client'\nconst x = () => { useI18n(); return <Card><Button /></Card> }`

  expect(addImports(source, modules)).toBe(
    `${source}\nimport { useI18n } from 'i18n';\nimport { Card, Button } from 'ui';`,
  )
})

test('names the file imports or declares itself are left alone', () => {
  for (const source of [
    `import { Button } from './mine'\nconst x = <Button />`,
    `import { Other as Button } from './mine'\nconst x = <Button />`,
    `function Button() {}\nconst x = <Button />`,
    `const { Button } = lib\nconst x = <Button />`,
  ]) {
    expect(addImports(source, modules)).toBe(source)
  }
})

test('text, comments and property names do not count as use', () => {
  const source = `// Button\nconst x = { Card: 'Button' }; x.Button; <p Card="1">Button</p>`

  expect(addImports(source, modules)).toBe(source)
})

test('a malformed list entry is an error, not a missing component', () => {
  expect(() => parseList(`const Button: any`)).toThrow('Button')
})
