# Lightroom Web Demo

Small Flask app that mirrors the local CLI workflow Sam uses for Lightroom automation. Adobe’s review team can run this to exercise the OAuth flow and API calls from a browser.

## Features
- Button to start the IMS OAuth authorization code flow
- Callback endpoint to exchange the `code` for tokens
- Button to call `GET /v2/catalogs`
- Form to call `POST /v2/catalogs/{catalogId}/albums`
- Results displayed as JSON on the page

## Setup
```bash
cd lightroom-web-demo
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Set environment variables before launching:
```bash
export LR_CLIENT_ID="08c1d5da25974fda9e0760daf40e2341"
export LR_CLIENT_SECRET="p8e-y4AF0W_PCfhZzjPUf3U_tBfcRWci7mt1"
export LR_REDIRECT_URI="https://YOUR_HOSTNAME/callback"  # must match Adobe console entry
export APP_SECRET_KEY="change-me"  # flask session secret
```

Run locally:
```bash
python app.py
```
The app listens on port `8080`. Use a tunnel (e.g. ngrok) or your hosting platform to expose `https://YOUR_HOSTNAME` so Adobe can reach it.

## Deployment hints
- Any simple Python host (Render, Fly.io, Railway, Cloud Run, etc.) works. Point the service at `gunicorn app:app`.
- Ensure the redirect URI in the Adobe Developer Console exactly matches the public URL `/callback`.
- HTTPS is required.

## What reviewers should do
1. Visit the home page.
2. Click **Authorize with Adobe**, sign in, and approve the scopes.
3. Click **List catalogs** to confirm `GET /v2/catalogs` works.
4. Paste a catalog ID and click **Create album** to confirm `POST /v2/catalogs/{catalogId}/albums` works.
5. Optional: repeat steps to observe token refresh.

This is equivalent to the CLI flow (run `lightroom_auth.py`, call `/catalogs`, post `/albums`).
