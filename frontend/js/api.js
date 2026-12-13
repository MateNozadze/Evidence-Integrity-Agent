async function requestJson(url, options = {}) {
    const response = await fetch(url, {
        headers: {
            "Content-Type": "application/json",
            ...(options.headers || {}),
        },
        ...options,
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        const message = data.detail || `Request failed with status ${response.status}`;
        throw new Error(typeof message === "string" ? message : JSON.stringify(message));
    }

    return data;
}

export function analyzeLog(logEntry) {
    return requestJson("/api/investigations/analyze", {
        method: "POST",
        body: JSON.stringify({ log_entry: logEntry }),
    });
}

export function resumeInvestigation(threadId, guidance) {
    return requestJson(`/api/investigations/${encodeURIComponent(threadId)}/resume`, {
        method: "POST",
        body: JSON.stringify({ guidance }),
    });
}

export function getInvestigationHistory(threadId) {
    return requestJson(`/api/investigations/${encodeURIComponent(threadId)}`);
}