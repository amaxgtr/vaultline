#!/usr/bin/env python3
"""
Quick health check against local or staging Vaultline API.
Usage: python scripts/check_api_health.py [base_url]
"""

import sys
import urllib.request
import json

BASE_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"

def check(path: str) -> dict:
    url = f"{BASE_URL}{path}"
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            return {"url": url, "status": r.status, "body": json.loads(r.read())}
    except Exception as e:
        return {"url": url, "error": str(e)}

if __name__ == "__main__":
    result = check("/health")
    print(json.dumps(result, indent=2))
    sys.exit(0 if "status" in result and result["status"] == 200 else 1)
