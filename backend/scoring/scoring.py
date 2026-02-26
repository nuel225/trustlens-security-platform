def calculate_trust_score(scan_result: dict):

    score = 100

    if scan_result["status"] != "online":
        return 0

    if not scan_result["https"]:
        score -= 30

    checks = scan_result.get("security_checks", {})

    if not checks.get("hsts"):
        score -= 10

    if not checks.get("x_content_type_options"):
        score -= 5

    if not checks.get("csp"):
        score -= 10

    if not checks.get("secure_cookies"):
        score -= 10

    if checks.get("suspicious_server"):
        score -= 5

    if score < 0:
        score = 0

    return score
