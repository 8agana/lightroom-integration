import os
import time
from typing import Optional

import requests
from flask import Flask, redirect, render_template, request, session, url_for, flash

AUTHORIZE_URL = "https://ims-na1.adobelogin.com/ims/authorize"
TOKEN_URL = "https://ims-na1.adobelogin.com/ims/token"
LR_API_BASE = "https://lr.adobe.io/v2"

CLIENT_ID = os.environ.get("LR_CLIENT_ID")
CLIENT_SECRET = os.environ.get("LR_CLIENT_SECRET")
REDIRECT_URI = os.environ.get("LR_REDIRECT_URI", "https://your-hostname.example.com/callback")
REQUESTED_SCOPES = os.environ.get("LR_SCOPES", "lr_rw lr_partner_sdk lr_partner_rendition_apis")

if not CLIENT_ID or not CLIENT_SECRET:
    raise RuntimeError("LR_CLIENT_ID and LR_CLIENT_SECRET must be set in the environment")

app = Flask(__name__)
app.secret_key = os.environ.get("APP_SECRET_KEY", "change-me")


def _token_exchange(payload: dict) -> dict:
    resp = requests.post(TOKEN_URL, data=payload, timeout=30)
    if resp.status_code != 200:
        raise RuntimeError(f"Token endpoint failure: {resp.status_code} {resp.text}")
    data = resp.json()
    data["expires_at"] = time.time() + data.get("expires_in", 3600)
    session["tokens"] = data
    return data


def _current_tokens() -> Optional[dict]:
    tokens = session.get("tokens")
    if not tokens:
        return None
    if tokens.get("expires_at", 0) > time.time() + 60:
        return tokens
    # try refresh
    refresh_token = tokens.get("refresh_token")
    if not refresh_token:
        session.pop("tokens", None)
        return None
    new_tokens = _token_exchange(
        {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
        }
    )
    return new_tokens


def _api_headers(access_token: str) -> dict:
    return {
        "Authorization": f"Bearer {access_token}",
        "x-api-key": CLIENT_ID,
        "Accept": "application/json",
        "Content-Type": "application/json",
    }


@app.route("/")
def index():
    tokens = session.get("tokens")
    catalogs = session.get("catalogs")
    album_result = session.pop("album_result", None)
    error = session.pop("error", None)
    return render_template(
        "index.html",
        client_id=CLIENT_ID,
        redirect_uri=REDIRECT_URI,
        scopes=REQUESTED_SCOPES,
        tokens=tokens,
        catalogs=catalogs,
        album_result=album_result,
        error=error,
    )


@app.route("/login")
def login():
    authorize_url = (
        f"{AUTHORIZE_URL}?client_id={CLIENT_ID}&response_type=code"
        f"&redirect_uri={REDIRECT_URI}&scope={REQUESTED_SCOPES}"
    )
    return redirect(authorize_url)


@app.route("/callback")
def callback():
    error = request.args.get("error")
    if error:
        session["error"] = f"Adobe returned an error: {error}"
        return redirect(url_for("index"))
    code = request.args.get("code")
    if not code:
        session["error"] = "No authorization code returned"
        return redirect(url_for("index"))

    try:
        _token_exchange(
            {
                "grant_type": "authorization_code",
                "code": code,
                "client_id": CLIENT_ID,
                "client_secret": CLIENT_SECRET,
                "redirect_uri": REDIRECT_URI,
            }
        )
        session["message"] = "Authorization complete."
    except Exception as exc:  # pylint: disable=broad-except
        session["error"] = f"Token exchange failed: {exc}"
    return redirect(url_for("index"))


@app.route("/catalogs")
def fetch_catalogs():
    tokens = _current_tokens()
    if not tokens:
        session["error"] = "Please authorize first."
        return redirect(url_for("index"))
    try:
        resp = requests.get(
            f"{LR_API_BASE}/catalogs",
            headers=_api_headers(tokens["access_token"]),
            timeout=30,
        )
        resp.raise_for_status()
        catalogs = resp.json()
        session["catalogs"] = catalogs
    except Exception as exc:  # pylint: disable=broad-except
        session["error"] = f"Catalog fetch failed: {exc}"
    return redirect(url_for("index"))


@app.route("/create-album", methods=["POST"])
def create_album():
    tokens = _current_tokens()
    if not tokens:
        session["error"] = "Authorize first."
        return redirect(url_for("index"))
    catalog_id = request.form.get("catalog_id", "").strip()
    album_name = request.form.get("album_name", "").strip()
    if not catalog_id or not album_name:
        session["error"] = "Catalog ID and Album Name are required."
        return redirect(url_for("index"))
    payload = {"name": album_name}
    try:
        resp = requests.post(
            f"{LR_API_BASE}/catalogs/{catalog_id}/albums",
            json=payload,
            headers=_api_headers(tokens["access_token"]),
            timeout=30,
        )
        session["album_result"] = {
            "status": resp.status_code,
            "body": resp.json() if resp.content else {},
        }
    except Exception as exc:  # pylint: disable=broad-except
        session["error"] = f"Album creation failed: {exc}"
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)), debug=True)
