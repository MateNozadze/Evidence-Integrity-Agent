import { analyzeLog, resumeInvestigation, getInvestigationHistory } from "./api.js";

const analyzeForm = document.getElementById("analyze-form");
const logInput = document.getElementById("log-input");
const analyzeBtn = document.getElementById("analyze-btn");
const clearBtn = document.getElementById("clear-btn");

const reviewSection = document.getElementById("review-section");
const interruptPrompt = document.getElementById("interrupt-prompt");
const resumeForm = document.getElementById("resume-form");
const guidanceInput = document.getElementById("guidance-input");
const resumeBtn = document.getElementById("resume-btn");

const statusBadge = document.getElementById("status-badge");
const activeThreadIdEl = document.getElementById("active-thread-id");
const errorBox = document.getElementById("error-box");
const responseOutput = document.getElementById("response-output");

const historyBtn = document.getElementById("history-btn");
const historyList = document.getElementById("history-list");

let currentThreadId = null;

function setStatus(text, stateClass = "") {
    statusBadge.textContent = text;
    statusBadge.className = stateClass;
}

function showError(message) {
    errorBox.textContent = message;
    errorBox.hidden = false;
}

function clearError() {
    errorBox.textContent = "";
    errorBox.hidden = true;
}

function setLoading(isLoading, label = "Analyzing...") {
    analyzeBtn.disabled = isLoading;
    resumeBtn.disabled = isLoading;
    historyBtn.disabled = isLoading;
    if (isLoading) {
        setStatus(label, "loading");
    }
}

function renderAnalysisResult(result) {
    currentThreadId = result.thread_id || currentThreadId;
    activeThreadIdEl.textContent = currentThreadId || "-";

    if (result.status === "paused_for_review") {
        setStatus("Paused for Review", "paused");
        interruptPrompt.textContent =
            result.interrupt_prompt || "Analyst review is required before continuing.";
        reviewSection.hidden = false;
        responseOutput.textContent =
            result.response || "Waiting for analyst guidance to complete investigation...";
        return;
    }

    reviewSection.hidden = true;
    guidanceInput.value = "";
    setStatus("Completed", "");
    responseOutput.textContent = result.response || "No response returned.";
}

function renderHistory(messages) {
    historyList.innerHTML = "";

    if (!messages || messages.length === 0) {
        historyList.textContent = "No messages recorded for this thread.";
        return;
    }

    for (const msg of messages) {
        const item = document.createElement("div");
        item.className = `history-item role-${msg.role}`;

        const roleEl = document.createElement("div");
        roleEl.className = "history-role";
        roleEl.textContent = msg.role;

        const contentEl = document.createElement("div");
        contentEl.className = "history-content";
        contentEl.textContent = msg.content || "(empty)";

        item.append(roleEl, contentEl);
        historyList.appendChild(item);
    }
}

analyzeForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const logEntry = logInput.value.trim();
    if (!logEntry) return;

    clearError();
    reviewSection.hidden = true;
    historyList.innerHTML = "";
    setLoading(true, "Analyzing...");

    try {
        const result = await analyzeLog(logEntry);
        renderAnalysisResult(result);
    } catch (error) {
        setStatus("Error", "paused");
        showError(error.message);
    } finally {
        setLoading(false);
    }
});

resumeForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const guidance = guidanceInput.value.trim();
    if (!guidance || !currentThreadId) return;

    clearError();
    setLoading(true, "Resuming...");

    try {
        const result = await resumeInvestigation(currentThreadId, guidance);
        renderAnalysisResult(result);
    } catch (error) {
        setStatus("Error", "paused");
        showError(error.message);
    } finally {
        setLoading(false);
    }
});

historyBtn.addEventListener("click", async () => {
    if (!currentThreadId) {
        showError("Run an analysis first to load its investigation history.");
        return;
    }

    clearError();
    setLoading(true, "Loading history...");

    try {
        const data = await getInvestigationHistory(currentThreadId);
        renderHistory(data.messages);
        setStatus("Ready", "");
    } catch (error) {
        setStatus("Error", "paused");
        showError(error.message);
    } finally {
        setLoading(false);
    }
});

clearBtn.addEventListener("click", () => {
    currentThreadId = null;
    logInput.value = "";
    guidanceInput.value = "";
    activeThreadIdEl.textContent = "-";
    responseOutput.textContent = "No analysis run yet.";
    historyList.innerHTML = "";
    reviewSection.hidden = true;
    clearError();
    setStatus("Ready", "");
});