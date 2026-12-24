const API_BASE = "http://127.0.0.1:8000/api";

const jobForm = document.getElementById("jobForm");
const uploadForm = document.getElementById("uploadForm");
const jobSelect = document.getElementById("jobSelect");
const resultsArea = document.getElementById("resultsArea");
const uploadStatus = document.getElementById("uploadStatus");
const uploadBtn = document.getElementById("uploadBtn");
const refreshMatches = document.getElementById("refreshMatches");
let matchesRequestId = 0;
const MAX_RESUME_BYTES = 10 * 1024 * 1024;

function resumeFileError(file) {
    if (!file || file.size === 0) return "Select a nonempty PDF resume.";
    if (file.size > MAX_RESUME_BYTES) return "Resume exceeds the 10 MB limit.";
    return null;
}

async function loadJobs() {
    try {
        const response = await fetch(API_BASE + "/jobs/");
        if (!response.ok) throw new Error("Could not load jobs");
        const jobs = await response.json();
        const selectedJob = jobSelect.value;
        
        jobSelect.innerHTML = '<option value="" disabled selected>Select a job...</option>';
        jobs.forEach(job => {
            const option = document.createElement("option");
            option.value = job.id;
            option.textContent = job.title;
            jobSelect.appendChild(option);
        });
        if (jobs.some(job => String(job.id) === selectedJob)) {
            jobSelect.value = selectedJob;
        } else {
            loadMatches("");
        }
    } catch (e) {
        console.error("Error loading jobs:", e);
        alert("Failed to load jobs. Is the backend running?");
    }
}

jobForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const title = document.getElementById("jobTitle").value;
    const description = document.getElementById("jobDescription").value;

    try {
        const response = await fetch(API_BASE + "/jobs/", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ title, description })
        });
        if (response.ok) {
            alert("Job created!");
            jobForm.reset();
            await loadJobs();
        } else {
            const error = await response.json().catch(() => ({}));
            alert(typeof error.detail === "string" ? error.detail : "Could not create job. Check the form and try again.");
        }
    } catch (e) {
        alert("Error creating job: " + e);
    }
});

uploadForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (uploadBtn.disabled) return;
    const jobId = jobSelect.value;
    const fileInput = document.getElementById("resumeFile");
    
    if (!jobId || !fileInput.files[0]) {
        alert("Please select a job and a file.");
        return;
    }

    const fileError = resumeFileError(fileInput.files[0]);
    if (fileError) {
        alert(fileError);
        return;
    }
    const formData = new FormData();
    formData.append("job_id", jobId);
    formData.append("file", fileInput.files[0]);

    uploadStatus.textContent = "Processing PDF and analyzing with LLM (this may take a few seconds)...";
    uploadStatus.classList.remove("hidden", "text-green-600", "text-red-600");
    uploadBtn.disabled = true;

    try {
        const response = await fetch(API_BASE + "/upload-resume/", {
            method: "POST",
            body: formData
        });
        
        const result = await response.json().catch(() => ({}));
        if (response.ok) {
            uploadStatus.textContent = result.demo_mode
                ? "Demo only: example score " + result.score + "/10. No candidate was saved."
                : "Success! Score: " + result.score + "/10";
            uploadStatus.classList.add("text-green-600");
            fileInput.value = "";
            if (!result.demo_mode && jobSelect.value === jobId) loadMatches(jobId);
        } else {
            uploadStatus.textContent = "Error: " + (typeof result.detail === "string" ? result.detail : "Upload failed. Please try again.");
            uploadStatus.classList.add("text-red-600");
        }
    } catch (e) {
        uploadStatus.textContent = "Error: " + e;
        uploadStatus.classList.add("text-red-600");
    } finally {
        uploadBtn.disabled = false;
    }
});

async function loadMatches(jobId) {
    const requestId = ++matchesRequestId;
    if (!jobId) {
        resultsArea.textContent = "Select a job to see matches.";
        return;
    }
    resultsArea.textContent = "Loading matches...";
    try {
        const response = await fetch(API_BASE + "/matches/" + encodeURIComponent(jobId));
        if (!response.ok) throw new Error("Could not load matches");
        const matches = await response.json();
        if (!Array.isArray(matches)) throw new Error("Invalid match response");
        if (requestId !== matchesRequestId || jobSelect.value !== jobId) return;
        
        resultsArea.innerHTML = "";
        
        if (matches.length === 0) {
            resultsArea.innerHTML = '<p class="text-gray-500 italic">No matches found for this job yet.</p>';
            return;
        }

        matches.forEach(match => {
            const card = document.createElement("div");
            card.className = "border border-gray-200 rounded-lg p-5 shadow-sm mb-4 bg-white hover:shadow-md transition-shadow";
            
            const scoreColor = match.score >= 7 ? "text-green-600" : (match.score >= 4 ? "text-yellow-600" : "text-red-600");
            
            const header = document.createElement("div");
            header.className = "flex justify-between items-start mb-2";
            const name = document.createElement("h3");
            name.className = "font-bold text-lg";
            name.textContent = match.filename || "Unnamed resume";
            const score = document.createElement("span");
            score.className = "font-bold text-xl " + scoreColor;
            score.textContent = match.score + "/10";
            header.append(name, score);

            const justification = document.createElement("p");
            justification.className = "text-sm mt-1 mb-2";
            justification.textContent = "Justification: " + (match.justification || "");

            const label = document.createElement("span");
            label.className = "text-xs font-semibold uppercase text-gray-500";
            label.textContent = "Extracted Skills:";
            const skills = document.createElement("div");
            skills.className = "flex flex-wrap gap-1 mt-1";
            const values = Array.isArray(match.skills) ? match.skills : [];
            for (const value of values) {
                const chip = document.createElement("span");
                chip.className = "bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded";
                chip.textContent = String(value);
                skills.appendChild(chip);
            }
            if (!values.length) skills.textContent = "None extracted";
            card.append(header, justification, label, skills);
            resultsArea.appendChild(card);
        });
    } catch (e) {
        if (requestId !== matchesRequestId || jobSelect.value !== jobId) return;
        resultsArea.textContent = "Could not load matches. Please try Refresh.";
        console.error("Error loading matches:", e);
    }
}

jobSelect.addEventListener("change", (e) => {
    loadMatches(e.target.value);
});

refreshMatches.addEventListener("click", () => {
    loadMatches(jobSelect.value);
});

loadJobs();
