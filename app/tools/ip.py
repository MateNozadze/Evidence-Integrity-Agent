import ipaddress

import requests
from langchain_core.tools import tool

from app.config import settings

ABUSEIPDB_URL = "https://api.abuseipdb.com/api/v2/check"
MALICIOUS_SCORE_THRESHOLD = 50


@tool
def check_ip(ip: str) -> str:
    """Check if an IP address is malicious using the AbuseIPDB API."""
    cleaned_ip = ip.strip()
    try:
        ipaddress.ip_address(cleaned_ip)
    except ValueError:
        return "ERROR: Invalid IP address format."

    try:
        response = requests.get(
            ABUSEIPDB_URL,
            headers={"Key": settings.abuseipdb_key, "Accept": "application/json"},
            params={"ipAddress": cleaned_ip, "maxAgeInDays": 90},
            timeout=settings.request_timeout,
        )
        response.raise_for_status()

        data = response.json()["data"]
        score = data["abuseConfidenceScore"]
        reports = data["totalReports"]
        country = data.get("countryCode", "N/A")

        if score > MALICIOUS_SCORE_THRESHOLD:
            return f"! MALICIOUS IP: {cleaned_ip} | Score: {score}/100 | Reports: {reports} | Country: {country}"
        return f" CLEAN IP: {cleaned_ip} | Score: {score}/100 | Country: {country}"
    except Exception as e:
        return f"Error checking IP: {str(e)}"
