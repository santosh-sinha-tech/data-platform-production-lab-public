'use strict';

const byId = (id) => document.getElementById(id);
const form = byId('scenario-form');
const labels = { premium: 'Fixed premium', cheapest: 'Cheapest eligible', 'quality-aware': 'Quality-aware' };
const defaults = { economy: [200, 600, 60], balanced: [750, 2100, 220], premium: [2500, 6500, 700] };
const rateNames = ['input', 'output', 'cached'];
const usd = new Intl.NumberFormat('en-US', {style: 'currency', currency: 'USD', maximumFractionDigits: 6});
const money = (nano) => nano == null ? '—' : usd.format(nano / 1e9);
const percent = (ratio) => ratio == null ? '—' : `${(ratio * 100).toFixed(1)}%`;
const decimal = (num) => num == null ? '—' : Number(num.toFixed(3)).toLocaleString('en-US');
const title = (value) => value.charAt(0).toUpperCase() + value.slice(1);
let result;
let generation = 0;

function element(tag, value, className) {
  const node = document.createElement(tag);
  if (value != null) node.textContent = value;
  if (className) node.className = className;
  return node;
}

function table(headers, rows, caption) {
  const wrap = element('div', null, 'table-scroll');
  wrap.tabIndex = 0;
  wrap.setAttribute('role', 'region');
  wrap.setAttribute('aria-label', caption);
  const grid = element('table');
  const head = grid.createTHead().insertRow();
  for (const label of headers) {
    const column = element('th', label);
    column.scope = 'col';
    head.append(column);
  }
  const body = grid.createTBody();
  for (const values of rows) {
    const row = body.insertRow();
    for (const value of values) row.append(element('td', value));
  }
  wrap.append(grid);
  return wrap;
}

for (const [model, prices] of Object.entries(defaults)) {
  const group = element('fieldset', null, 'price-row');
  group.append(element('legend', title(model)));
  for (const [index, name] of rateNames.entries()) {
    const label = element('label', title(name));
    const input = element('input');
    Object.assign(input, {type: 'number', name: `${model}_${name}`, min: '0', max: '100000',
      required: true, defaultValue: String(prices[index])});
    label.append(input);
    group.append(label);
  }
  byId('price-fields').append(group);
}

function renderOverview(report, baseline) {
  const delta = report.total - baseline.total;
  const comparison = delta === 0 ? 'Same spend' : `${money(Math.abs(delta))} ${delta < 0 ? 'less' : 'more'}`;
  const items = [
    ['Total expenditure', money(report.total)], ['Cost per passing outcome', money(report.per_pass)],
    ['Quality-pass rate', percent(report.quality_rate)], ['Tenant daily budget used', percent(report.budget_utilization)],
    ['Failed-request direct spend', money(report.failed)], ['Spend vs. baseline', comparison],
    ['Cost per request', money(report.per_request)], ['Cost per completed request', money(report.per_success)],
    ['Projected 30-day spend', money(report.projected_30d)], ['Retry share of direct cost', percent(report.retry_pct)],
    ['Fallback share of direct cost', percent(report.fallback_pct)], ['Passing outcomes', `${report.passed} / ${report.count}`]
  ];
  byId('tiles').replaceChildren(...items.map(([label, value]) => {
    const card = element('div', null, 'tile');
    card.append(element('span', label), element('strong', value));
    return card;
  }));
}

function render() {
  if (!result) return;
  const report = result.strategies[byId('strategy').value];
  const baseline = result.strategies[byId('baseline').value];
  renderOverview(report, baseline);
  byId('routes').replaceChildren(
    table(['Strategy', 'Spend', 'Quality pass', 'Cost / pass', 'Model p50', 'Budget rejected', 'Policy rejected'],
      Object.entries(result.strategies).map(([id, row]) => [labels[id], money(row.total), percent(row.quality_rate),
        money(row.per_pass), row.simulated_p50_ms == null ? '—' : `${row.simulated_p50_ms} ms`,
        row.budget_rejected, row.policy_rejected]), 'Routing comparison'),
    element('p', 'Model p50 sums simulated attempt latencies per executed workflow. Strategy A uses premium and one retry. Strategy B uses the cheapest latency-eligible first model, with one retry and a premium fallback. Strategy C bounds the whole chain.', 'caption')
  );
  const groups = report.allocations[byId('dimension').value];
  byId('costs').replaceChildren(
    element('p', `Direct ${money(report.direct)} · Shared ${money(report.shared)} · Unallocated ${money(report.unallocated)} · Reconciled: ${report.reconciled ? 'Yes' : 'No'}`, 'callout'),
    table(['Group', 'Direct cost', 'Allocated cost', 'Attempts', 'Passing attempts', 'Mean evaluated quality'],
      groups.map((row) => [title(row.label), money(row.cost), money(row.allocated), row.attempts, row.passed,
        row.avg_quality == null ? '—' : `${decimal(row.avg_quality)} / 100`]), 'Cost attribution'),
    element('p', `Completed requests ${money(report.completed_direct)} · Quality-failing completed requests ${money(report.quality_failed_direct)} · Retrieval ${money(report.retrieval)} · Tools ${money(report.tool)} · Retries ${money(report.retry)} · Fallbacks ${money(report.fallback)}. A fallback is also a retry. Shared cost is allocated at tenant level.`, 'caption')
  );
  const chart = element('div', null, 'cost-bars');
  const maxCost = Math.max(1, ...groups.map((row) => row.cost));
  for (const row of groups) {
    const bar = element('div', null, 'cost-bar');
    const measure = element('meter');
    measure.max = maxCost;
    measure.value = row.cost;
    measure.setAttribute('aria-label', `${row.label} direct cost ${money(row.cost)}`);
    bar.append(element('span', title(row.label)), measure, element('strong', money(row.cost)));
    chart.append(bar);
  }
  if (groups.length) byId('costs').prepend(chart);
  const budget = byId('budget-report');
  budget.replaceChildren(
    element('p', `${report.budget_rejected} budget rejections · ${report.warnings} warning scopes · ${report.budget_ok ? 'All observed balances within ceiling; no funds held after settlement.' : 'Budget invariant failed.'}`, 'callout'),
    table(['Request', 'Tenant / app', 'Status', 'Reserved', 'Settled', 'Released'],
      report.examples.map((row) => [row.id + 1, `${row.tenant} / ${row.app}`, title(row.status),
        money(row.reserved), money(row.settled), money(row.released)]), 'Budget reservation examples')
  );
  const details = element('details');
  details.append(element('summary', 'View daily and monthly balances'),
    table(['Scope', 'Period', 'Ceiling', 'Spent', 'Held'], report.budgets.map((row) => [
      row.scope, row.period, money(row.ceiling), money(row.spent), money(row.held)]), 'Budget balances'));
  budget.append(details);
  const falsePositives = result.anomalies.filter((row) => row.detected && !row.expected).length;
  const falseNegatives = result.anomalies.filter((row) => !row.detected && row.expected).length;
  byId('findings').replaceChildren(
    element('p', `Injected condition: ${title(result.scenario.replaceAll('-', ' '))} · Cheapest-strategy cost delta: ${money(result.scenario_delta)} · ${falsePositives} false positives · ${falseNegatives} false negatives`, 'callout'),
    table(['Signal', 'Observed', 'Threshold', 'Unit', 'Expected', 'Actual'],
      result.anomalies.map((row) => [row.label, decimal(row.value), decimal(row.threshold), row.unit,
        row.expected ? 'Alert' : 'Clear', row.detected ? 'Alert' : 'Clear']), 'Cost anomaly signals'),
    element('p', 'Thresholds use a separate seeded historical workload and the configured multiplier. Cost delta uses the same seed and settings with the injection disabled. Changes in workload mix and budget can affect alerts.', 'caption')
  );
}

async function run() {
  const id = ++generation;
  const status = byId('run-status');
  const fields = Object.fromEntries(new FormData(form));
  const pricing = {};
  for (const model of Object.keys(defaults)) {
    pricing[model] = {};
    for (const name of rateNames) {
      pricing[model][name] = Number(fields[`${model}_${name}`]);
      delete fields[`${model}_${name}`];
    }
  }
  for (const field of Object.keys(fields)) {
    if (!['scenario', 'shared_policy'].includes(field)) fields[field] = Number(fields[field]);
  }
  status.textContent = 'Running the three strategies…';
  try {
    const response = await fetch('/api/run', {
      method: 'POST', cache: 'no-store',
      headers: {'Content-Type': 'application/json'}, body: JSON.stringify({...fields, pricing})
    });
    const payload = await response.json();
    if (id !== generation) return;
    if (!response.ok) {
      status.textContent = payload.detail || 'The scenario could not complete.';
      return;
    }
    result = payload;
    render();
    status.textContent = `Replay complete · seed ${result.seed} · ${title(result.scenario.replaceAll('-', ' '))}`;
  } catch {
    if (id === generation) status.textContent = 'The lab is unavailable. Try again shortly.';
  }
}

form.addEventListener('submit', (event) => { event.preventDefault(); run(); });
form.addEventListener('reset', () => {
  generation++;
  byId('run-status').textContent = 'Inputs reset. Run the scenario to update results.';
});
byId('preset').addEventListener('click', () => {
  form.elements.scenario.value = 'retry-storm';
  form.elements.scenario.focus();
});
for (const id of ['strategy', 'baseline', 'dimension']) byId(id).addEventListener('change', render);

async function showBenchmarks() {
  const panel = byId('benchmark-report');
  try {
    const response = await fetch('/api/benchmarks', {cache: 'no-store'});
    if (!response.ok) throw new Error('No recorded measurements');
    const data = await response.json();
    panel.replaceChildren(element('p', data.method, 'callout'), table(
      ['Requests', 'Strategy', 'Runs', 'Requests/s range', 'Gateway p50 / p95 / p99 (ms)', 'RSS peak (MiB)'],
      data.summary.map((row) => [row.count.toLocaleString(), labels[row.strategy], row.repeats,
        row.throughput.map(decimal).join('–'), row.gateway_ms.map(decimal).join(' / '),
        decimal(row.rss_mib)]), 'Measured local benchmark summary'));
  } catch {
    panel.textContent = 'Recorded local measurements are unavailable.';
  }
}
run();
showBenchmarks();
