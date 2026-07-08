const form = document.querySelector("#predictionForm");
const submitButton = document.querySelector("#submitButton");
const emptyState = document.querySelector("#emptyState");
const result = document.querySelector("#result");
const riskBadge = document.querySelector("#riskBadge");
const riskLabel = document.querySelector("#riskLabel");
const riskMessage = document.querySelector("#riskMessage");
const meterFill = document.querySelector("#meterFill");
const confidence = document.querySelector("#confidence");
const confidenceValue = document.querySelector("#confidenceValue");
const errorBox = document.querySelector("#errorBox");

function getFormPayload() {
  const formData = new FormData(form);
  return Object.fromEntries(formData.entries());
}

function showError(message) {
  errorBox.textContent = message;
  errorBox.classList.remove("hidden");
  result.classList.add("hidden");
  emptyState.classList.add("hidden");
}

function showResult(data) {
  const isHighRisk = data.prediction === 1;
  const score = data.probability ?? (isHighRisk ? 75 : 25);

  riskBadge.textContent = isHighRisk ? "Risk detected" : "Lower risk";
  riskBadge.className = `risk-badge ${isHighRisk ? "high" : "low"}`;
  riskLabel.textContent = data.label;
  riskMessage.textContent = data.message;
  confidenceValue.textContent = data.probability === null ? "--" : `${data.probability}%`;
  meterFill.style.width = `${Math.max(5, Math.min(score, 100))}%`;
  meterFill.style.background = isHighRisk ? "#dc5f48" : "#23875b";
  confidence.textContent = data.probability === null
    ? "Probability was not available for this model."
    : `Model confidence: ${data.probability}%`;

  errorBox.classList.add("hidden");
  emptyState.classList.add("hidden");
  result.classList.remove("hidden");
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  submitButton.disabled = true;
  submitButton.textContent = "Predicting...";

  try {
    const response = await fetch("/predict", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(getFormPayload()),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Unable to make a prediction.");
    }

    showResult(data);
  } catch (error) {
    showError(error.message);
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = "Predict Heart Risk";
  }
});
