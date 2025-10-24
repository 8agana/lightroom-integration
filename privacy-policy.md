# Lightroom Integration Privacy Policy

_Effective October 24, 2025_

## 1. Overview

This policy governs the Lightroom Integration (“the App”) operated by Sam Atagana Photography. The App runs on the local devices that Sam authorizes and connects to Adobe Lightroom (cloud) through Adobe’s public APIs. The App is not offered to the general public and is used solely to automate the internal culling and delivery workflow described in the Photography MCP documentation.

## 2. Data We Access

- **Adobe Lightroom catalog metadata**: album, collection, and asset identifiers needed to organize events.
- **Uploaded assets**: RAW or JPEG files that Sam selects for ingestion into Lightroom.
- **Authentication tokens**: OAuth access and refresh tokens issued by Adobe for the Lightroom API.

The App does **not** collect end-customer personal information beyond what is stored in Lightroom’s catalog. The App does not inspect or transmit payment information.

## 3. Data Storage & Retention

- Lightroom catalog metadata and assets remain within Adobe’s cloud service once uploaded.
- OAuth tokens are stored locally at `~/.config/codex/lightroom_tokens.json` and never leave Sam’s devices.
- Operational logs are written to local disk for troubleshooting and are purged during routine maintenance.
- No data is transmitted to third-party services other than Adobe Lightroom.

## 4. How We Use the Data

- Create and organize Lightroom folders and albums that align with competition start orders.
- Upload selected photos and apply predefined presets.
- Track automation success/failure for internal QA.

The App uses the minimum scopes required for these actions (`lr_rw`, `lr_partner_sdk`). Data is processed automatically and only for the stated photography workflow.

## 5. Data Sharing

We do not sell, rent, or share Lightroom data with any third parties. Data remains under Sam Atagana Photography’s control. If additional collaborators are granted access, they operate under the same local environment and are bound by this policy.

## 6. Revoking Access

You may revoke the App’s Lightroom access at any time by:

1. Deauthorizing the application from the Adobe account security page (`https://account.adobe.com/security`).
2. Deleting the local token file at `~/.config/codex/lightroom_tokens.json`.
3. Removing the App’s executable files from your device.

Upon revocation, no further data is accessed or processed. Existing Lightroom assets remain in your catalog until you delete them manually.

## 7. Security Measures

- Tokens and configuration files are stored on encrypted macOS volumes.
- All API communication occurs over HTTPS using Adobe’s OAuth 2.0 flow.
- The App is open source within the LegacyMind workspace, enabling inspection and auditing of the codebase.

## 8. Contact

Questions about this policy can be sent to `samataganaphotography@gmail.com`.

## 9. Changes to This Policy

We may update this policy as the workflow evolves. The latest version is always available in this repository. Material changes will be noted in the project changelog.
