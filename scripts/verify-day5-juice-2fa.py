"""Check synthetic account password login and 2FA transition on local Juice Shop."""

import json
import sys
import urllib.error
import urllib.request
import uuid

import pyotp


def call(base, path, *, payload=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    request = urllib.request.Request(
        base + path,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers=headers,
        method="POST" if payload is not None else "GET",
    )
    try:
        response = urllib.request.urlopen(request, timeout=10)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        data = response.read()
        return response.status, json.loads(data) if data else {}


def main(base):
    base = base.rstrip("/")
    if not base.startswith("http://127.0.0.1:"):
        raise ValueError("Only a loopback HTTP target is permitted")
    marker = uuid.uuid4().hex
    email = f"secureloop-2fa-{marker}@example.invalid"
    password = f"LabOnly-{marker}"
    status, _ = call(base, "/api/Users", payload={"email": email, "password": password})
    assert status == 201
    status, body = call(base, "/rest/user/login", payload={"email": email, "password": password})
    assert status == 200
    token = body["authentication"]["token"]
    status, setup = call(base, "/rest/2fa/status", token=token)
    assert status == 200 and setup["setup"] is False
    status, _ = call(base, "/rest/2fa/setup", token=token, payload={
        "password": password,
        "setupToken": setup["setupToken"],
        "initialToken": pyotp.TOTP(setup["secret"]).now(),
    })
    assert status == 200
    status, challenge = call(base, "/rest/user/login", payload={"email": email, "password": password})
    assert status == 401 and challenge.get("status") == "totp_token_required"
    assert isinstance(challenge.get("data", {}).get("tmpToken"), str)
    print(json.dumps({"target": base, "checks": {
        "synthetic_account_created": 201,
        "password_login_before_2fa": 200,
        "two_factor_setup": 200,
        "password_login_requires_totp": 401,
    }}, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: verify-day5-juice-2fa.py http://127.0.0.1:PORT")
    main(sys.argv[1])
