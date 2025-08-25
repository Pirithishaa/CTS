const API_URL = "http://127.0.0.1:5000";
async function uploadFile() {
  const fileInput = document.getElementById("fileInput");
  if (!fileInput.files.length) {
    showMessage("⚠️ Please select a CSV file first.");
    return;
  }
  const formData = new FormData();
  formData.append("file", fileInput.files[0]);
  showMessage("Uploading...");
  try {
    const res = await fetch(`${API_URL}/upload`, { method: "POST", body: formData });
    const data = await res.json();
    showMessage(data.message);
  } catch (err) {
    showMessage("❌ Upload failed. Please try again.");
  }
}
async function predict() {
  showMessage("Running prediction...");
  try {
    const res = await fetch(`${API_URL}/predict`, { method: "POST" });
    const data = await res.json();
    showMessage(data.message);
  } catch (err) {
    showMessage("❌ Prediction failed. Please try again.");
  }
}
function downloadPredictions() {
  showMessage("Preparing download...");
  window.location.href = `${API_URL}/download_predictions`;
}
function showMessage(msg) {
  document.getElementById("message").innerText = msg;
}
