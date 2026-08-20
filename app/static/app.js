const logsInput = document.querySelector("#logs");
const sampleSelect = document.querySelector("#sample-select");
const sourceSelect = document.querySelector("#source");
const engineSelect = document.querySelector("#engine");
const analyzeButton = document.querySelector("#analyze");
const result = document.querySelector("#result");
const emptyState = document.querySelector("#empty-state");
const errorBox = document.querySelector("#error");
const severity = document.querySelector("#severity");

function fillList(selector, items) {
  const node = document.querySelector(selector);
  node.replaceChildren(...items.map((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    return li;
  }));
}

async function loadSamples() {
  const response = await fetch("/api/samples");
  const samples = await response.json();
  for (const sample of samples) {
    const option = document.createElement("option");
    option.value = sample.id;
    option.textContent = sample.title;
    sampleSelect.append(option);
  }
}

sampleSelect.addEventListener("change", async () => {
  if (!sampleSelect.value) return;
  const response = await fetch(`/api/samples/${sampleSelect.value}`);
  const sample = await response.json();
  logsInput.value = sample.logs;
  sourceSelect.value = sample.source;
});

analyzeButton.addEventListener("click", async () => {
  if (logsInput.value.trim().length < 10) {
    errorBox.textContent = "Ajoutez au moins quelques lignes de logs.";
    errorBox.classList.remove("hidden");
    return;
  }

  analyzeButton.disabled = true;
  analyzeButton.querySelector("span:first-child").textContent = "Analyse en cours…";
  errorBox.classList.add("hidden");

  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({
        logs: logsInput.value,
        source: sourceSelect.value,
        engine: engineSelect.value,
      }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Analyse impossible");

    document.querySelector("#summary").textContent = data.summary;
    fillList("#causes", data.probable_causes);
    fillList("#evidence", data.evidence);
    fillList("#actions", data.recommended_actions);
    document.querySelector("#confidence").textContent = `CONFIANCE ${Math.round(data.confidence * 100)}%`;
    document.querySelector("#duration").textContent = `${data.duration_ms} MS`;
    document.querySelector("#redactions").textContent = `${data.redactions} MASQUAGE(S)`;
    severity.textContent = data.severity.toUpperCase();
    severity.className = `severity ${data.severity}`;
    emptyState.classList.add("hidden");
    result.classList.remove("hidden");
  } catch (error) {
    result.classList.add("hidden");
    emptyState.classList.remove("hidden");
    errorBox.textContent = error.message;
    errorBox.classList.remove("hidden");
    severity.textContent = "ERREUR";
    severity.className = "severity high";
  } finally {
    analyzeButton.disabled = false;
    analyzeButton.querySelector("span:first-child").textContent = "Analyser l’incident";
  }
});

loadSamples().catch(() => {
  errorBox.textContent = "Impossible de charger les scénarios.";
  errorBox.classList.remove("hidden");
});
