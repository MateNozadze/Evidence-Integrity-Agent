from app.tools.hashes import check_hash_malwarebazaar, check_hash_virustotal
from app.tools.ip import check_ip
from app.tools.log import analyze_log

ALL_TOOLS = [check_ip, check_hash_malwarebazaar, check_hash_virustotal, analyze_log]
TOOL_REGISTRY = {t.name: t for t in ALL_TOOLS}
