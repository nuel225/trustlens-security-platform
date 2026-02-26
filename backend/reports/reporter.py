from datetime import datetime


def generate_report(scan_result: dict, score: int):

    if scan_result["status"] != "online":
        return {
            "summary": "Target host unreachable.",
            "score": 0,
            "issues": [
                {
                    "id": "TL-000",
                    "title": "Host Unreachable",
                    "severity": "High",
                    "description": "TrustLens could not establish a connection to the target domain.",
                    "recommendation": "Verify DNS resolution and server availability."
                }
            ],
            "narrative": "TrustLens was unable to complete the assessment due to connectivity failure.",
            "timestamp": str(datetime.utcnow())
        }

    checks = scan_result.get("security_checks", {})
    issues = []

    # HTTPS
    if not scan_result["https"]:
        issues.append({
            "id": "TL-001",
            "title": "HTTPS Not Enforced",
            "severity": "High",
            "description": "The website does not enforce HTTPS encryption.",
            "recommendation": "Implement TLS and redirect HTTP traffic to HTTPS."
        })

    # HSTS
    if not checks.get("hsts"):
        issues.append({
            "id": "TL-002",
            "title": "Strict-Transport-Security Missing",
            "severity": "Medium",
            "description": "HSTS header not detected. Users may be vulnerable to downgrade attacks.",
            "recommendation": "Enable HSTS with an appropriate max-age value."
        })

    # CSP
    if not checks.get("csp"):
        issues.append({
            "id": "TL-003",
            "title": "Content Security Policy Missing",
            "severity": "High",
            "description": "No enforced CSP detected. Increased XSS exposure risk.",
            "recommendation": "Implement a restrictive Content-Security-Policy header."
        })

    # Secure Cookies
    if not checks.get("secure_cookies"):
        issues.append({
            "id": "TL-004",
            "title": "Cookies Missing Security Flags",
            "severity": "Medium",
            "description": "Cookies may not use Secure and/or HttpOnly flags.",
            "recommendation": "Set Secure and HttpOnly flags on session cookies."
        })

    # Summary
    if score >= 85:
        summary = "Security posture aligns with modern web security best practices."
    elif score >= 70:
        summary = "Security posture is generally strong with minor hardening opportunities."
    elif score >= 50:
        summary = "Moderate security risk exposure identified."
    else:
        summary = "Significant security weaknesses detected."

    narrative = f"""
TrustLens conducted a structured web security posture assessment.

The domain achieved a Trust Score of {score}/100.

Identified risks were categorized by severity and mapped against
modern browser defense mechanisms and transport-layer protections.

Remediation of High severity findings should be prioritized to
reduce exposure to injection, session hijacking, or downgrade attacks.
"""

    return {
        "summary": summary,
        "score": score,
        "issues": issues,
        "narrative": narrative.strip(),
        "timestamp": str(datetime.utcnow())
    }
