import re

import requests
from langchain_core.tools import tool

from app.config import settings

HEX_HASH_RE = re.compile(r"^[0-9a-fA-F]{32}$|^[0-9a-fA-F]{40}$|^[0-9a-fA-F]{64}$")
MALWAREBAZAAR_URL = "https://mb-api.abuse.ch/api/v1/"
VIRUSTOTAL_URL = "https://www.virustotal.com/api/v3/files/{}"


@tool
def check_hash_malwarebazaar(file_hash: str) -> str:
    """Check if a file hash is known malware using MalwareBazaar."""
    cleaned_hash = file_hash.strip().lower()
    if not HEX_HASH_RE.match(cleaned_hash):
        return "ERROR: Invalid file hash format."

    try:
        response = requests.post(
            MALWAREBAZAAR_URL,
            data={"query": "get_info", "hash": cleaned_hash},
            timeout=settings.request_timeout,
        )
        response.raise_for_status()
        data = response.json()

        if data.get("query_status") == "hash_not_found":
            return f" CLEAN HASH: {cleaned_hash} not found in MalwareBazaar."

        info = data["data"][0]
        return (
            f"! MALWARE DETECTED: {info.get('file_name', 'unknown')} | "
            f"Type: {info.get('file_type', 'unknown')} | "
            f"Signature: {info.get('signature') or 'unknown'}"
        )
    except Exception as e:
        return f"Error checking hash with MalwareBazaar: {str(e)}"


@tool
def check_hash_virustotal(file_hash: str) -> str:
    """Check if a file hash is malicious using VirusTotal (70+ engines)."""
    cleaned_hash = file_hash.strip()
    if not HEX_HASH_RE.match(cleaned_hash):
        return f"Invalid file hash: {file_hash}"

    try:
        response = requests.get(
            VIRUSTOTAL_URL.format(cleaned_hash),
            headers={"x-apikey": settings.virustotal_key},
            timeout=settings.request_timeout,
        )

        if response.status_code == 404:
            return f" CLEAN: Hash {cleaned_hash} not found in VirusTotal."

        response.raise_for_status()
        stats = response.json()["data"]["attributes"]["last_analysis_stats"]
        malicious = stats.get("malicious", 0)
        total = sum(stats.values())

        if malicious > 0:
            return f"! MALWARE: {malicious}/{total} engines flagged this file as malicious."
        return f" CLEAN: 0/{total} engines flagged this file."
    except Exception as e:
        return f"Error checking VirusTotal: {str(e)}"
