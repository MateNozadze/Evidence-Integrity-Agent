from langchain_core.tools import tool

SUSPICIOUS_KEYWORDS = ("failed login", "unauthorized", "sql injection", "<script>")


@tool
def analyze_log(log_entry: str) -> str:
    """Analyze a system log entry and determine if it's suspicious or normal."""
    text = log_entry.lower()
    for keyword in SUSPICIOUS_KEYWORDS:
        if keyword in text:
            return f"! SUSPICIOUS: detected '{keyword}' in log."
    return " NORMAL: no threats detected."
