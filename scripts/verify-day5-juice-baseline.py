"""Record benign baseline responses from the local pinned Juice Shop image."""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        return None


def request(base, path, *, body=None):
    req = urllib.request.Request(
        base + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type": "application/json"} if body is not None else {},
        method="POST" if body is not None else "GET",
    )
    try:
        response = urllib.request.build_opener(NoRedirect).open(req, timeout=10)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        return response.status, response.headers.get("Location")


def main(base):
    base = base.rstrip("/")
    if not base.startswith("http://127.0.0.1:"):
        raise ValueError("Only a loopback HTTP target is permitted")
    login, _ = request(base, "/rest/user/login", body={"email": "'", "password": "synthetic-only"})
    search, _ = request(base, "/rest/products/search?q=" + urllib.parse.quote("'", safe=""))
    untrusted = "https://example.invalid/?marker=https://github.com/juice-shop/juice-shop"
    redirect, location = request(base, "/redirect?to=" + urllib.parse.quote(untrusted, safe=""))
    assert login in (401, 500)
    assert search in (200, 500)
    assert redirect == 302 and location == untrusted
    print(json.dumps({"target": base, "checks": {
        "literal_quote_login_status": login,
        "literal_quote_search_status": search,
        "untrusted_redirect_status": redirect,
    }}, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: verify-day5-juice-baseline.py http://127.0.0.1:PORT")
    main(sys.argv[1])
