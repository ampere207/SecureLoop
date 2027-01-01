"""Bounded HTTP regression checks for the local patched Juice Shop image."""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        return None


def request(base, path, *, method="GET", payload=None):
    body = json.dumps(payload).encode() if payload is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    req = urllib.request.Request(base + path, data=body, headers=headers, method=method)
    opener = urllib.request.build_opener(NoRedirect)
    try:
        response = opener.open(req, timeout=10)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        data = response.read()
        try:
            parsed = json.loads(data)
        except (ValueError, UnicodeDecodeError):
            parsed = None
        return response.status, response.headers.get("Location"), parsed


def main(base):
    base = base.rstrip("/")
    if not base.startswith("http://127.0.0.1:"):
        raise ValueError("Only a loopback HTTP target is permitted")
    marker = uuid.uuid4().hex
    email = f"secureloop-day5-{marker}@example.invalid"
    password = f"LabOnly-{marker}"
    results = {}

    status, _, _ = request(base, "/api/Users", method="POST", payload={"email": email, "password": password})
    assert status == 201, f"synthetic account creation returned {status}"
    results["synthetic_account_created"] = status

    status, _, body = request(base, "/rest/user/login", method="POST", payload={"email": email, "password": password})
    assert status == 200 and isinstance(body, dict) and body.get("authentication", {}).get("token")
    results["valid_login"] = status

    status, _, body = request(base, "/rest/user/login", method="POST", payload={"email": "' or 1=1--", "password": password})
    assert status == 401 and (not isinstance(body, dict) or not body.get("authentication"))
    results["sql_shaped_email_rejected"] = status

    normal = urllib.parse.quote("apple")
    status, _, body = request(base, f"/rest/products/search?q={normal}")
    assert status == 200 and isinstance(body, dict) and len(body.get("data", [])) > 0
    results["normal_search"] = status

    punctuation = urllib.parse.quote("'", safe="")
    status, _, body = request(base, f"/rest/products/search?q={punctuation}")
    assert status == 200 and isinstance(body, dict)
    results["sql_punctuation_as_data"] = status

    wildcard = urllib.parse.quote("%__secureloop_no_match__%", safe="")
    status, _, body = request(base, f"/rest/products/search?q={wildcard}")
    assert status == 200 and isinstance(body, dict) and body.get("data") == []
    results["wildcards_as_literals"] = status

    trusted = "https://github.com/juice-shop/juice-shop"
    status, location, _ = request(base, "/redirect?to=" + urllib.parse.quote(trusted, safe=""))
    assert status == 302 and location == trusted
    results["allowed_redirect"] = status

    untrusted = "https://example.invalid/?marker=" + trusted
    status, location, _ = request(base, "/redirect?to=" + urllib.parse.quote(untrusted, safe=""))
    assert status == 406 and location is None
    results["untrusted_redirect_rejected"] = status

    print(json.dumps({"target": base, "checks": results}, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: verify-day5-juice-http.py http://127.0.0.1:PORT")
    main(sys.argv[1])
