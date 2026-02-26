import requests


def scan_website(url: str):

    try:
        headers = {
            "User-Agent": "TrustLens-Security-Scanner/1.0"
        }

        response = requests.get(
            url,
            timeout=10,
            headers=headers,
            allow_redirects=True
        )

        site_headers = dict(response.headers)

        https = url.startswith("https")

        # --- Security Header Checks ---
        hsts = "Strict-Transport-Security" in site_headers
        x_content = "X-Content-Type-Options" in site_headers
        csp = "Content-Security-Policy" in site_headers

        # --- Cookie Security Check ---
        cookies_secure = False
        if "Set-Cookie" in site_headers:
            cookie_header = site_headers["Set-Cookie"]
            if "Secure" in cookie_header and "HttpOnly" in cookie_header:
                cookies_secure = True

        # --- Suspicious Server Check ---
        server = site_headers.get("Server", "").lower()
        suspicious_server = False
        if "apache" in server or "nginx" in server:
            suspicious_server = True

        # --- Redirect Check ---
        redirected = len(response.history) > 0

        return {
            "url": url,
            "status": "online",
            "https": https,
            "headers": site_headers,
            "security_checks": {
                "hsts": hsts,
                "x_content_type_options": x_content,
                "csp": csp,
                "secure_cookies": cookies_secure,
                "suspicious_server": suspicious_server,
                "redirected": redirected
            },
            "risk": "low" if https else "high"
        }

    except requests.exceptions.RequestException as e:

        print("Scan Error:", e)

        return {
            "url": url,
            "status": "offline",
            "https": False,
            "headers": {},
            "security_checks": {},
            "risk": "high"
        }
