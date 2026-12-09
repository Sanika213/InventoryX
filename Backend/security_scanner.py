
import re
from datetime import datetime


class SecurityScanner:

    SQL_INJECTION_PATTERNS = [
        r"(\bUNION\b\s+\bSELECT\b)",
        r"(\bOR\b\s+['\"]?\d+['\"]?\s*=\s*['\"]?\d+)",
        r"(--|#|/\*)",
        r"(\bDROP\b\s+\bTABLE\b)",
        r"(\bDELETE\b\s+\bFROM\b)",
        r"(\bINSERT\b\s+\bINTO\b)",
        r"(\bUPDATE\b\s+\w+\s+\bSET\b)"
    ]

    XSS_PATTERNS = [
        r"<\s*script\b",
        r"javascript\s*:",
        r"onerror\s*=",
        r"onload\s*=",
        r"<\s*iframe\b"
    ]

    def scan_input(self, value):

        if value is None:
            return {
                "safe": False,
                "risk": "HIGH",
                "issues": ["Input is missing"]
            }

        text = str(value)
        issues = []

        for pattern in self.SQL_INJECTION_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                issues.append("Possible SQL Injection detected")
                break

        for pattern in self.XSS_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                issues.append("Possible XSS attack detected")
                break

        if len(text) > 1000:
            issues.append("Input length exceeds 1000 characters")

        if issues:
            return {
                "safe": False,
                "risk": "HIGH",
                "issues": issues
            }

        return {
            "safe": True,
            "risk": "LOW",
            "issues": []
        }

    def scan_data(self, data):

        results = []

        if not isinstance(data, dict):
            return {
                "status": "error",
                "message": "Input must be a dictionary"
            }

        for field, value in data.items():

            result = self.scan_input(value)

            results.append({
                "field": field,
                "safe": result["safe"],
                "risk": result["risk"],
                "issues": result["issues"]
            })

        unsafe_count = sum(
            1 for item in results if not item["safe"]
        )

        return {
            "status": "success",
            "scan_time": datetime.now().isoformat(),
            "total_fields": len(results),
            "unsafe_fields": unsafe_count,
            "results": results
        }


security_scanner = SecurityScanner()
