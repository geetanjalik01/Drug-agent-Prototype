async function postJSON(url, data) {
    const r = await fetch(url, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(data)
    });
    return r.json();
}

async function getJSON(url) {
    const r = await fetch(url);
    return r.json();
}

const startBtn = document.getElementById("startBtn");
const nameInput = document.getElementById("name");
const jobCard = document.getElementById("jobCard");
const resultsArea = document.getElementById("resultsArea");

const progressBar = document.getElementById("progressBar");
const percentText = document.getElementById("percent");
const agentList = document.getElementById("agentList");

const downloadBtn = document.getElementById("downloadBtn");
const downloadBtn2 = document.getElementById("downloadBtn2");

let pollInterval = null;
let currentJobId = null;


// START PIPELINE
startBtn.onclick = async () => {
    const name = nameInput.value.trim();

    if (!name) {
        alert("Please enter a drug/molecule name.");
        return;
    }

    // Start job
    const res = await postJSON("/start_pipeline", { name });
    currentJobId = res.job_id;

    // Show progress card
    jobCard.style.display = "block";
    resultsArea.style.display = "none";

    // Reset UI
    progressBar.style.width = "0%";
    percentText.innerText = "0%";
    agentList.innerHTML = "";
    downloadBtn.style.display = "none";
    downloadBtn2.style.display = "none";

    pollStatus(currentJobId);
};

// POLL STATUS + BUILD UI
async function pollStatus(jobId) {

    pollInterval = setInterval(async () => {

        const status = await getJSON(`/status/${jobId}`);

        // Update progress
        progressBar.style.width = status.progress + "%";
        percentText.innerText = status.progress + "%";

        // Show agents
        const fullResults = await getJSON(`/results/${jobId}`);
        const results = fullResults.results || {};

        agentList.innerHTML = "";
        Object.keys(results).forEach(agent => {
            const tag = document.createElement("div");
            tag.className = "agent";
            tag.innerHTML = `<span>⚡</span> ${agent}`;
            agentList.appendChild(tag);
        });

        // If completed
        if (status.status === "COMPLETED") {
            clearInterval(pollInterval);

            // Enable both download buttons
            downloadBtn.style.display = "inline-block";
            downloadBtn2.style.display = "inline-block";

            downloadBtn.onclick = () => {
                window.location.href = `/download/${jobId}`;
            };

            downloadBtn2.onclick = () => {
                window.location.href = `/download/${jobId}`;
            };

            // Show results
            resultsArea.style.display = "block";
            document.getElementById("resultsBox").innerText = JSON.stringify(results, null, 4);
        }

    }, 800);
}
