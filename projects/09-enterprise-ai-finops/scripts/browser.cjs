'use strict';

const assert = require('node:assert/strict');
const { mkdir, writeFile } = require('node:fs/promises');
const { join } = require('node:path');
const { performance } = require('node:perf_hooks');
const { chromium } = require('playwright');

const base = new URL(process.argv[2] || 'http://127.0.0.1:8000');
const output = process.argv[3];
const chrome = process.env.CHROME_PATH;
const scenarios = ['duplicate', 'token-growth', 'retry-storm', 'fallback', 'tool-surge',
  'tenant-spike', 'price-change', 'model-failure', 'evaluation-failure', 'partial-workflow'];

async function completed(page, scenario = 'Normal') {
  await page.waitForFunction(() => document.querySelector('#run-status').textContent.startsWith('Replay complete'));
  assert.match(await page.locator('#run-status').innerText(), new RegExp(scenario, 'i'));
}

async function run(page, scenario) {
  const response = page.waitForResponse((item) => item.url().endsWith('/api/run'));
  await page.getByRole('button', { name: 'Run scenario' }).click();
  assert.equal((await response).status(), 200);
  await completed(page, scenario);
}

async function main() {
  if (output) await mkdir(output, { recursive: true });
  const browser = await chromium.launch({ executablePath: chrome });
  const errors = [];
  const version = browser.version();
  const config = { width: 1440, height: 900 };
  const desktop = await browser.newPage({ viewport: config, reducedMotion: 'reduce' });
  desktop.setDefaultNavigationTimeout(90000);
  desktop.on('pageerror', (error) => errors.push(error.message));
  desktop.on('console', (message) => { if (message.type() === 'error') errors.push(`${message.text()} (${message.location().url})`); });
  async function screenshot(page, filename, selector, fullPage = false) {
    if (!output) return;
    const path = join(output, filename + '.png');
    if (selector) await page.locator(selector).screenshot({ path });
    else await page.screenshot({ path, fullPage });
  }

  try {
    const started = performance.now();
    const response = await desktop.goto(base.href);
    assert.equal(response.status(), 200);
    assert.match(response.headers()['content-security-policy'], /frame-ancestors 'none'/);
    assert.equal(response.headers()['cache-control'], 'no-store');
    if (base.protocol === 'https:') assert.match(response.headers()['strict-transport-security'], /max-age/);
    await completed(desktop);
    const initialReadyMs = performance.now() - started;
    const health = await desktop.request.get(new URL('/health', base).href);
    assert.deepEqual(await health.json(), { status: 'ok' });
    const repo = desktop.getByRole('link', { name: 'GitHub ↗' });
    assert.match(await repo.getAttribute('href'), /^https:\/\/github\.com\/santosh-sinha-tech\/data-platform-production-lab-public/);
    assert.equal(await desktop.getByRole('link', { name: 'ElevateMantra ↗' }).getAttribute('href'), 'https://www.elevatemantra.com/');
    await desktop.keyboard.press('Tab');
    assert.equal(await desktop.evaluate(() => document.activeElement.textContent), 'Skip to content');
    await desktop.keyboard.press('Enter');
    await desktop.getByRole('heading', { name: 'Benchmark results' }).waitFor();
    await desktop.locator('#benchmark-report table').waitFor();
    await desktop.evaluate(() => window.scrollTo(0, 0));
    await screenshot(desktop, 'desktop-landing');
    for (const [filename, selector] of [['executive-dashboard', '#overview'],
      ['routing-comparison', '#routing'], ['architecture-overview', '#architecture'],
      ['benchmark-dashboard', '#benchmarks']]) {
      await screenshot(desktop, filename, selector);
    }
    await screenshot(desktop, 'desktop-full', null, true);

    for (const strategy of ['premium', 'cheapest', 'quality-aware']) {
      await desktop.getByLabel('View strategy').selectOption(strategy);
      await desktop.getByLabel('Compare to').selectOption(strategy);
      await desktop.getByText('Same spend', { exact: true }).waitFor();
    }
    for (const dimension of ['tenant', 'app', 'model', 'workflow']) {
      await desktop.getByLabel('Group by').selectOption(dimension);
      assert.ok(await desktop.locator('#costs tbody tr').count());
    }
    await desktop.getByLabel('Group by').selectOption('tenant');
    await screenshot(desktop, 'cost-attribution', '#attribution');

    await desktop.getByRole('button', { name: 'Load retry storm' }).click();
    assert.equal(await desktop.getByLabel('Failure scenario').inputValue(), 'retry-storm');
    await desktop.getByText('Budget periods, allocation and custom model prices').click();
    const controls = { requests: '130', complex_pct: '55', quality: '78', latency_ms: '2300',
      tenant_budget_cents: '70', daily_budget_pct: '45', warning_pct: '70',
      shared_cents: '2', anomaly_multiplier: '1.25', days: '34' };
    for (const [name, value] of Object.entries(controls)) await desktop.locator(`[name="${name}"]`).fill(value);
    await desktop.getByLabel('Shared allocation').selectOption('direct-weighted');
    await desktop.locator('[name="economy_input"]').fill('650');
    await desktop.getByLabel('App monthly budget').fill('1');
    await run(desktop, 'retry storm');
    await screenshot(desktop, 'budget-enforcement', '#budgets');
    await desktop.getByText('View daily and monthly balances').click();
    assert.ok(await desktop.locator('#budget-report details tbody tr').count());
    await desktop.getByText('View daily and monthly balances').click();
    await desktop.getByRole('button', { name: 'Reset inputs' }).click();
    assert.equal(await desktop.getByLabel('App monthly budget').inputValue(), '60');

    const warm = [];
    for (const scenario of scenarios) {
      await desktop.getByLabel('Failure scenario').selectOption(scenario);
      const before = performance.now();
      await run(desktop, scenario.replaceAll('-', ' '));
      warm.push(performance.now() - before);
      if (scenario === 'tool-surge') await screenshot(desktop, 'anomaly-lab', '#anomalies');
    }

    // Delivery order is deliberately reversed to check that the UI ignores stale responses.
    await desktop.route('**/api/run', async (route) => {
      const outgoing = route.request().postDataJSON();
      const response = await route.fetch();
      if (outgoing.seed === 123) await new Promise((resolve) => setTimeout(resolve, 700));
      await route.fulfill({ response });
    });
    await desktop.getByLabel('Workload seed').fill('123');
    await desktop.getByRole('button', { name: 'Run scenario' }).click();
    await desktop.getByLabel('Workload seed').fill('124');
    await desktop.getByRole('button', { name: 'Run scenario' }).click();
    await desktop.waitForFunction(() => document.querySelector('#run-status').textContent.includes('seed 124'));
    await desktop.waitForTimeout(850);
    assert.match(await desktop.locator('#run-status').innerText(), /seed 124/);
    await desktop.unroute('**/api/run');

    const layouts = [config];
    for (const size of [{ width: 768, height: 1024 }, { width: 390, height: 844 }]) {
      const page = await browser.newPage({ viewport: size, reducedMotion: 'reduce' });
      page.on('pageerror', (error) => errors.push(error.message));
      page.on('console', (message) => { if (message.type() === 'error') errors.push(`${message.text()} (${message.location().url})`); });
      await page.goto(base.href);
      await completed(page);
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth));
      layouts.push(size);
      if (size.width === 390) {
        await screenshot(page, 'mobile-landing');
        await screenshot(page, 'mobile-playground', '#playground');
      }
      await page.close();
    }
    assert.deepEqual(errors, []);
    const evidence = { target: base.protocol === 'https:' ? base.href : 'local loopback',
      chromium: version, initialReadyMs, warmReplayMs: warm, layouts, scenarios,
      staleResponseIgnored: true, htmlLinksVerified: true, browserErrors: errors };
    if (output) await writeFile(join(output, 'browser-report.json'), JSON.stringify(evidence, null, 2) + '\n');
    console.log(JSON.stringify(evidence));
  } finally {
    await browser.close();
  }
}
main().catch((error) => { console.error(error); process.exitCode = 1; });
