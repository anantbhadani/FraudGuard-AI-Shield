const API_URL = (window.FRAUDGUARD_API_URL || "").replace(/\/$/, "");
let currentCurrency = "₹";
let allTransactions = [];
const latestTransactions = new Map();
const byId = (id) => document.getElementById(id);
const apiConfigured = Boolean(API_URL);

const countrySelector = byId("country-selector");
countrySelector.addEventListener("change", (event) => {
  const option = event.target.options[event.target.selectedIndex];
  currentCurrency = option.dataset.currency || "₹";
  const code = event.target.value;
  byId("country-flag").src = `https://flagcdn.com/w40/${code === "eu" ? "eu" : code}.png`;
  renderLogs();
});

const riskChart = new Chart(byId("riskChart").getContext("2d"), {
  type: "line",
  data: { labels: [], datasets: [{ label: "Risk score (%)", data: [],
    borderColor: "#6366f1", backgroundColor: "rgba(99,102,241,.1)", fill: true, tension: .35 }] },
  options: { responsive: true, plugins: { legend: { display: false } },
    scales: { y: { beginAtZero: true, max: 100 }, x: { grid: { display: false } } } }
});

function showApiStatus(message, ok = false) {
  const status = document.querySelector(".system-status span");
  status.textContent = message;
  const dot = document.querySelector(".status-indicator");
  dot.style.background = ok ? "#10b981" : "#ef4444";
  dot.style.boxShadow = ok ? "0 0 10px #10b981" : "0 0 10px #ef4444";
}

async function apiFetch(path, options = {}) {
  if (!apiConfigured) throw new Error("Backend API URL is not configured. Set it in frontend/config.js after deploying the Flask service.");
  const response = await fetch(`${API_URL}${path}`, options);
  let body = {};
  try { body = await response.json(); } catch (_) { body = {}; }
  if (!response.ok) throw new Error(body.error || `Request failed (${response.status})`);
  return body;
}

function textCell(parent, tag, className, value) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  node.textContent = value == null ? "—" : String(value);
  parent.appendChild(node);
  return node;
}

function renderLogs() {
  const list = byId("transaction-logs");
  list.replaceChildren();
  if (!allTransactions.length) {
    textCell(list, "div", "log-item loading", apiConfigured ? "No transactions returned by the API." : "Dashboard preview: configure the backend API to load predictions.");
    return;
  }
  allTransactions.forEach((txn) => {
    const item = document.createElement("div");
    item.className = `log-item ${txn.is_suspicious ? "suspicious" : ""}`;
    const info = document.createElement("div"); info.className = "log-info";
    textCell(info, "div", "log-amount", `${currentCurrency}${Number(txn.transaction_amount || 0).toLocaleString()}`);
    textCell(info, "span", "", `${txn.id || "TXN"} • ${["Mobile","Web","API"][Number(txn.device_type)] || "Unknown"}`);
    const actions = document.createElement("div"); actions.className = "log-actions";
    const risk = textCell(actions, "div", "log-risk", `${Number(txn.risk_score || 0).toFixed(2)}% Risk`);
    risk.style.color = txn.is_suspicious ? "#ef4444" : "#10b981";
    const button = textCell(actions, "button", "btn-view-more", "View More");
    button.type = "button";
    button.addEventListener("click", () => showTransactionDetails(txn.id));
    item.append(info, actions); list.appendChild(item);
  });
}

function showTransactionDetails(id) {
  const txn = latestTransactions.get(id);
  if (!txn) return;
  const content = byId("modal-details-content");
  content.replaceChildren();
  const rows = [
    ["Transaction ID", txn.id], ["User ID", txn.user_id],
    ["Amount", `${currentCurrency}${Number(txn.transaction_amount || 0).toLocaleString()}`],
    ["Time (hour)", txn.transaction_hour == null ? "—" : `${txn.transaction_hour}:00`],
    ["Device", ["Mobile","Web","API"][Number(txn.device_type)] || "Unknown"],
    ["Location change", txn.location_change ? "Yes" : "No"],
    ["Risk", `${txn.risk_score}% (${txn.is_suspicious ? "Suspicious" : "Not flagged"})`],
    ["XGBoost score", `${txn.details?.ai_intelligence ?? "—"}%`],
    ["Anomaly score", `${txn.details?.anomaly_score ?? "—"}%`],
    ["Rule score", `${txn.details?.rule_flags ?? "—"}%`]
  ];
  rows.forEach(([label, value]) => {
    const row = document.createElement("div"); row.className = "detail-row";
    textCell(row, "span", "detail-label", label);
    textCell(row, "span", "detail-value", value);
    content.appendChild(row);
  });
  const reason = document.createElement("div"); reason.className = "detail-reasoning";
  textCell(reason, "strong", "", "Risk explanation");
  textCell(reason, "p", "", txn.reasoning || "No explanation supplied.");
  content.appendChild(reason);
  byId("details-modal").classList.remove("hidden");
}

byId("close-modal").addEventListener("click", () => byId("details-modal").classList.add("hidden"));
window.addEventListener("click", (event) => {
  if (event.target === byId("details-modal")) byId("details-modal").classList.add("hidden");
});

function updateChart(transactions) {
  if (!transactions.length) return;
  const avg = transactions.reduce((sum, txn) => sum + Number(txn.risk_score || 0), 0) / transactions.length;
  riskChart.data.labels.push(new Date().toLocaleTimeString());
  riskChart.data.datasets[0].data.push(Number(avg.toFixed(2)));
  if (riskChart.data.labels.length > 10) {
    riskChart.data.labels.shift(); riskChart.data.datasets[0].data.shift();
  }
  riskChart.update();
  byId("avg-risk").textContent = `${avg.toFixed(1)}%`;
}

async function fetchTransactions() {
  try {
    const data = await apiFetch("/stream");
    if (!Array.isArray(data)) throw new Error("Unexpected stream response.");
    data.forEach((txn) => latestTransactions.set(txn.id, txn));
    allTransactions = data;
    byId("tx-count").textContent = String(data.length);
    byId("threat-count").textContent = String(data.filter(t => t.is_suspicious).length);
    renderLogs(); updateChart(data); showApiStatus("API connected", true);
  } catch (error) {
    showApiStatus("API unavailable", false);
    if (!allTransactions.length) {
      const logs = byId("transaction-logs"); logs.replaceChildren();
      textCell(logs, "div", "log-item loading", error.message);
    }
    console.error(error);
  }
}

byId("prediction-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = event.currentTarget.querySelector("button[type=submit]");
  const original = button.textContent; button.textContent = "Analyzing…"; button.disabled = true;
  const payload = {
    user_id: byId("user-id").value.trim(),
    transaction_amount: Number(byId("txn-amount").value),
    transaction_hour: new Date().getHours(),
    location_change: Number(byId("txn-location").value),
    device_type: Number(byId("txn-device").value),
    status: byId("txn-status").value
  };
  const resultDiv = byId("prediction-result");
  try {
    const result = await apiFetch("/predict", { method: "POST",
      headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
    resultDiv.replaceChildren();
    resultDiv.classList.remove("hidden", "safe", "fraud");
    resultDiv.classList.add(result.is_suspicious ? "fraud" : "safe");
    textCell(resultDiv, "h4", "", `Result: ${result.is_suspicious ? "SUSPICIOUS" : "NOT FLAGGED"}`);
    textCell(resultDiv, "p", "", `Risk score: ${result.risk_score}% | XGBoost: ${result.details.ai_intelligence}% | Rule score: ${result.details.rule_flags}%`);
    const explain = document.createElement("div"); explain.className = "xai-reasoning";
    textCell(explain, "strong", "", "Risk explanation");
    textCell(explain, "p", "", result.reasoning);
    resultDiv.appendChild(explain);
  } catch (error) {
    resultDiv.replaceChildren(); resultDiv.classList.remove("hidden","safe","fraud");
    textCell(resultDiv, "p", "", error.message);
    resultDiv.classList.remove("hidden");
  } finally { button.textContent = original; button.disabled = false; }
});

byId("csv-upload").addEventListener("change", async (event) => {
  const file = event.target.files[0]; if (!file) return;
  const status = byId("upload-status"); status.textContent = "Validating and training…";
  const form = new FormData(); form.append("file", file);
  try {
    const result = await apiFetch("/upload", { method: "POST", body: form });
    status.textContent = result.status;
    alert(`Training complete. Precision: ${result.metrics.precision}; Recall: ${result.metrics.recall}`);
    await fetchTransactions();
  } catch (error) { status.textContent = error.message; }
  finally { event.target.value = ""; }
});

byId("refresh-btn").addEventListener("click", fetchTransactions);
if (apiConfigured) fetchTransactions();
else {
  showApiStatus("Backend not configured", false);
  byId("transaction-logs").replaceChildren();
  textCell(byId("transaction-logs"), "div", "log-item loading",
    "Static dashboard is ready. Deploy the Flask API and set frontend/config.js to enable predictions.");
}
setInterval(() => { if (apiConfigured) fetchTransactions(); }, 15000);
