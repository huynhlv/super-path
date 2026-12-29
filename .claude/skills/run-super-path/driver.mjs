#!/usr/bin/env node
// Drives the SuperPath web app in headless Chromium. One command per line on
// stdin; stops at the first failure (exit 1) and saves failure.png.
// Quote arguments that contain spaces. Selectors are Playwright selectors.
import { existsSync, mkdirSync, readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { createInterface } from 'node:readline'
import { fileURLToPath } from 'node:url'
import { chromium } from 'playwright-core'

const RUN = join(dirname(fileURLToPath(import.meta.url)), '.run')
const SHOTS = join(RUN, 'shots')
mkdirSync(SHOTS, { recursive: true })
const portFile = join(RUN, 'web.port')
const port = existsSync(portFile) ? readFileSync(portFile, 'utf8').trim() : '3100'
const BASE = process.env.WEB_URL ?? `http://localhost:${port}`

const browser = await chromium.launch()
const page = await browser.newPage({ viewport: { width: 1280, height: 900 }, locale: 'en-AU' })
page.setDefaultTimeout(15_000)
const problems = []
page.on('console', (m) => m.type() === 'error' && problems.push(`console: ${m.text()}`))
page.on('pageerror', (e) => problems.push(`pageerror: ${e.message}`))
page.on('requestfailed', (r) => problems.push(`requestfailed: ${r.method()} ${r.url()} ${r.failure()?.errorText}`))

async function shot(name = 'shot') {
  const path = join(SHOTS, `${name}.png`)
  await page.screenshot({ path, fullPage: true, animations: 'disabled' })
  return path
}

// The selects are Base UI popups, not <select>: open, click the option, and
// wait for the popup to go so it does not cover the next click or screenshot.
async function select(trigger, label) {
  await page.click(trigger)
  await page.getByRole('option', { name: label, exact: true }).click()
  await page.getByRole('listbox').waitFor({ state: 'hidden' })
}

// `stack.sh up` makes a new one each time. Set DEMO_PASSWORD for another server.
function demoPassword() {
  return process.env.DEMO_PASSWORD ?? readFileSync(join(RUN, 'demo-password'), 'utf8').trim()
}

const commands = {
  nav: async (path = '/') => { await page.goto(new URL(path, BASE).href); return page.url() },
  login: async (user = 'sarah-synthetic', password = demoPassword()) => {
    await page.goto(BASE)
    await page.fill('#username', user)
    await page.fill('#password', password)
    await page.click('button[type=submit]')
    await page.waitForSelector('table')
  },
  fill: (sel, value) => page.fill(sel, value),
  click: (sel) => page.click(sel),
  upload: (sel, file) => page.setInputFiles(sel, file),
  press: (key) => page.keyboard.press(key),
  select,
  filter: (label) => select('#category-filter', label),
  lang: (label) => select('#language-select', label),
  wait: async (sel) => { await page.waitForSelector(sel) },
  text: (sel = 'body') => page.innerText(sel),
  rows: async () => (await page.locator('tbody tr').allInnerTexts()).map((r) => r.replace(/\s*\t\s*/g, ' | ')).join('\n'),
  viewport: async (w, h) => { await page.setViewportSize({ width: +w, height: +h }) },
  eval: async (js) => JSON.stringify(await page.evaluate(js)),
  ss: shot,
  problems: () => problems.join('\n') || 'none',
}

const parse = (line) =>
  [...line.matchAll(/'([^']*)'|"([^"]*)"|(\S+)/g)].map((m) => m[1] ?? m[2] ?? m[3])

let code = 0
for await (const raw of createInterface({ input: process.stdin })) {
  const line = raw.trim()
  if (!line || line.startsWith('#')) continue
  const [name, ...args] = parse(line)
  console.log(`> ${line}`)
  try {
    if (!Object.hasOwn(commands, name)) throw new Error(`unknown command; have: ${Object.keys(commands).join(' ')}`)
    const out = await commands[name](...args)
    if (out !== undefined && out !== null) console.log(out)
  } catch (error) {
    console.error(`FAILED: ${error.message}`)
    console.error(`screenshot: ${await shot('failure').catch(() => 'unavailable')}`)
    code = 1
    break
  }
}
if (problems.length) console.log(`--- browser problems ---\n${problems.join('\n')}`)
await browser.close()
process.exit(code)
