async function scanWebsite() {

    const scanBtn = document.querySelector("button");
scanBtn.disabled = true;
scanBtn.innerText = "Scanning...";

    const urlInput = document.getElementById("urlInput");
    const url = urlInput.value.trim();

    if (!url) {
        alert("Please enter a valid URL.");
        return;
    }

    const loading = document.getElementById("loading");
    loading.style.display = "block";

    try {

        const response = await fetch(`http://127.0.0.1:8000/scan?url=${url}`);
        const data = await response.json();

        loading.style.display = "none";

        const resultsDiv = document.getElementById("results");
        resultsDiv.style.display = "block";

        const report = data.report;
        window.latestReport = report;

        scanBtn.disabled = false;
scanBtn.innerText = "Scan";


        // Animate Score
        animateScore(report.score);

        document.getElementById("summaryText").innerText = report.summary;
        document.getElementById("timestampText").innerText = report.timestamp;

        // Severity counting
        let high = 0, medium = 0, low = 0;

        report.issues.forEach(issue => {
            if (issue.severity === "High") high++;
            else if (issue.severity === "Medium") medium++;
            else low++;
        });

        document.getElementById("highCount").innerText = high;
        document.getElementById("mediumCount").innerText = medium;
        document.getElementById("lowCount").innerText = low;

        const container = document.getElementById("issuesContainer");
        container.innerHTML = "";

        report.issues.forEach(issue => {

            const card = document.createElement("div");
            card.className = "issue-card";

            const severityClass =
                issue.severity === "High" ? "badge-high" :
                issue.severity === "Medium" ? "badge-medium" :
                "badge-low";

            card.innerHTML = `
                <strong>${issue.id} — ${issue.title}</strong>
                <span class="badge ${severityClass}">${issue.severity}</span>
                <p>${issue.description}</p>
                <button onclick="showRecommendation(\`${issue.recommendation}\`)">
                    View Recommendation
                </button>
            `;

            container.appendChild(card);
        });

        document.getElementById("narrativeText").innerText = report.narrative;

    } catch (error) {
        loading.style.display = "none";
        alert("Error scanning website. Make sure backend is running.");
        console.error(error);

        scanBtn.disabled = false;
scanBtn.innerText = "Scan";

    }
}


// 🔵 Animated Score
function animateScore(score) {

    const circle = document.getElementById("scoreCircle");
    let current = 0;

    const interval = setInterval(() => {

        if (current >= score) {
            clearInterval(interval);
        }

        document.getElementById("scoreValue").innerText = current;

        let color;
        if (score >= 70) color = "#16a34a";
        else if (score >= 50) color = "#f59e0b";
        else color = "#dc2626";

        circle.style.background =
            `conic-gradient(${color} ${current}%, #334155 ${current}%)`;

        current++;

    }, 10);
}


// 🔐 Modal
function showRecommendation(text) {
    document.getElementById("modalText").innerText = text;
    document.getElementById("recommendationModal").style.display = "block";
}

function closeModal() {
    document.getElementById("recommendationModal").style.display = "none";
}


// ⌨️ Enter Key Support
document.addEventListener("DOMContentLoaded", function () {
    document.getElementById("urlInput")
        .addEventListener("keypress", function (event) {
            if (event.key === "Enter") {
                scanWebsite();
            }
        });
});


// 📄 PDF Export
async function downloadPDF() {

    if (!window.latestReport) {
        alert("No report available.");
        return;
    }

    const response = await fetch("http://127.0.0.1:8000/export-pdf", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(window.latestReport)
    });

    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);

    const a = document.createElement("a");
    a.href = url;
    a.download = "trustlens_report.pdf";
    a.click();
}

function showRecommendation(text) {
    const modal = document.getElementById("recommendationModal");
    document.getElementById("modalText").innerText = text;
    modal.style.display = "block";
    modal.classList.add("show");
}

function closeModal() {
    const modal = document.getElementById("recommendationModal");
    modal.classList.remove("show");
    setTimeout(() => {
        modal.style.display = "none";
    }, 300);
}

function focusScan() {
    document.getElementById("scanPanel").scrollIntoView({ behavior: "smooth" });
}

