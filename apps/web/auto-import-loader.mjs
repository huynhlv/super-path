// Adds the imports for the names listed in src/auto-imports.d.ts.
import { readFile } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'
import ts from 'typescript'

const SRC = fileURLToPath(new URL('./src/', import.meta.url))
const LIST = `${SRC}auto-imports.d.ts`

/** Map each `const Name: typeof import('module').Name` line to its module. */
export function parseList(declarations) {
  const modules = new Map()
  for (const line of declarations.split('\n')) {
    if (!/^\s*const\s/.test(line)) continue
    const match = line.match(/^\s*const (\w+): typeof import\('([^']+)'\)\.\1$/)
    if (!match) throw new Error(`auto-imports.d.ts: cannot read "${line.trim()}"`)
    modules.set(match[1], match[2])
  }
  return modules
}

/** Names the file already declares or imports at the top level. */
function topLevelNames(file) {
  const names = new Set()
  const add = (name) => {
    if (!name) return
    if (ts.isIdentifier(name)) names.add(name.text)
    else name.elements?.forEach((element) => add(element.name))
  }
  for (const statement of file.statements) {
    if (ts.isImportDeclaration(statement)) {
      const clause = statement.importClause
      add(clause?.name)
      const bindings = clause?.namedBindings
      if (bindings && ts.isNamespaceImport(bindings)) add(bindings.name)
      else bindings?.elements.forEach((element) => add(element.name))
    } else if (ts.isVariableStatement(statement)) {
      statement.declarationList.declarations.forEach((d) => add(d.name))
    } else {
      add(statement.name)
    }
  }
  return names
}

export function addImports(source, modules, fileName = 'file.tsx') {
  const file = ts.createSourceFile(fileName, source, ts.ScriptTarget.Latest, true)
  const taken = topLevelNames(file)
  const wanted = new Map()

  const visit = (node) => {
    if (ts.isIdentifier(node) && modules.has(node.text) && !taken.has(node.text)) {
      const { parent } = node
      const isPropertyName =
        (ts.isPropertyAccessExpression(parent) ||
          ts.isPropertyAssignment(parent) ||
          ts.isJsxAttribute(parent)) &&
        parent.name === node
      if (!isPropertyName) {
        const module = modules.get(node.text)
        wanted.set(module, (wanted.get(module) ?? new Set()).add(node.text))
      }
    }
    ts.forEachChild(node, visit)
  }
  visit(file)

  // Imports are hoisted, so they can go last. That keeps 'use client' first and
  // leaves line numbers unchanged.
  return [...wanted].reduce(
    (code, [module, names]) =>
      `${code}\nimport { ${[...names].join(', ')} } from '${module}';`,
    source,
  )
}

export default async function autoImportLoader(source) {
  const callback = this.async()
  if (!this.resourcePath.startsWith(SRC)) return callback(null, source)
  try {
    this.addDependency(LIST)
    const modules = parseList(await readFile(LIST, 'utf8'))
    callback(null, addImports(source, modules, this.resourcePath))
  } catch (error) {
    callback(error)
  }
}
