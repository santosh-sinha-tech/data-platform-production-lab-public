const form = document.querySelector("#controls");
const status = document.querySelector("#status");
const output = document.querySelector("#output");
const root = "https://github.com/santosh-sinha-tech/data-platform-production-lab-public";
const projectPath = "projects/08-enterprise-ai-data-security";
const docs = document.querySelector("#docs");
for (const [label, path] of Object.entries({
  "Project 08 source on GitHub": "",
  "Architecture review": "architecture/architecture.md",
  "Threat model on GitHub": "architecture/threat-model.md",
  "Benchmark methodology": "results/benchmark.md",
})) {
  const li = document.createElement("li");
  const link = document.createElement("a");
  link.textContent = label;
  link.href = path ? root + "/blob/main/" + projectPath + "/" + path : root + "/tree/main/" + projectPath;
  li.append(link);
  docs.append(li);
}

async function request(path, options) {
  const response = await fetch(path, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Request failed");
  return data;
}

let latestRun = 0;

async function simulate() {
  const runId = ++latestRun;
  const fields = Object.fromEntries(new FormData(form));
  fields.enabled = fields.enabled === "true";
  output.replaceChildren();
  status.textContent = "Running…";
  try {
    const data = await request("/api/run", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(fields),
    });
    if (runId !== latestRun) return;
    status.textContent = data.scenario + " · " + data.status;
    for (const [key, title] of Object.entries({
      original: "Original synthetic input",
      model_input: "Model input",
      model_response: "Simulated model response",
      response: "Authorized response",
      events: "Classification, decisions and audit events",
    })) {
      const card = document.createElement("article");
      const heading = document.createElement("h3");
      const value = document.createElement("pre");
      heading.textContent = title;
      value.textContent = data[key] !== null && typeof data[key] === "object" ? JSON.stringify(data[key], null, 2) : data[key] ?? "Held";
      card.append(heading, value);
      output.append(card);
    }
  } catch (error) {
    if (runId === latestRun) status.textContent = error.message;
  }
}
form.addEventListener("submit", event => {
  event.preventDefault();
  simulate();
});
Promise.all([request("/api/catalog"), request("/api/failures")]).then(([catalog, evidence]) => {
  for (const [id, name] of Object.entries(catalog)) {
    const button = document.createElement("button");
    button.textContent = name;
    button.addEventListener("click", () => {
      const result = evidence[id];
      document.querySelector("#failure-evidence").textContent =
        result.status + " · " + result.observed + ". Control: " + result.control +
        ". Residual risk: " + result.residual_risk + "." +
        ("OPQ".includes(id) ? " Evidence from isolated tests." : "");
      if ("OPQ".includes(id)) return;
      form.reset();
      form.elements.scenario.value = id;
      if (id === "N") form.elements.role.value = "analyst";
      simulate();
      document.querySelector("#playground").scrollIntoView();
    });
    if (!"OPQ".includes(id)) {
      form.elements.scenario.add(new Option(name, id));
    }
    document.querySelector("#failure-options").append(button);
  }
  form.querySelector("button").disabled = false;
  status.textContent = "";
}).catch(() => { status.textContent = "Scenarios unavailable. Reload to retry."; });
request("/api/benchmark").then(data => {
  const target = document.querySelector("#benchmark");
  const corpus = data.accuracy.at(-1);
  const pct = value => (value * 100).toFixed(1) + "%";
  const summary = document.createElement("p");
  summary.textContent = corpus.size.toLocaleString() + " labeled records · Precision " +
    pct(corpus.precision) + " · Recall " + pct(corpus.recall) + " · F1 " + pct(corpus.f1) +
    " · " + data.disclosure.prevented + " of " + data.disclosure.cases + " fixture disclosures prevented";
  const table = document.createElement("table");
  const header = table.createTHead().insertRow();
  for (const label of ["Workers", "Checks", "P50 ms", "P95 ms", "P99 ms", "Requests/s"]) {
    const cell = document.createElement("th");
    cell.scope = "col";
    cell.textContent = label;
    header.append(cell);
  }
  const body = table.createTBody();
  for (const row of data.latency) {
    const tr = body.insertRow();
    for (const value of [row.workers, row.enabled ? "On" : "Off", row.p50_ms.toFixed(3),
      row.p95_ms.toFixed(3), row.p99_ms.toFixed(3), Math.round(row.requests_per_second)]) {
      tr.insertCell().textContent = value;
    }
  }
  target.append(summary, table);
}).catch(() => { document.querySelector("#benchmark").textContent = "Benchmark evidence unavailable."; });
