# TES QR Entry Passes

Automated digital entry pass generator and ticket validator built in Python (`Pillow` + `qrcode`) for the **Technical & Entrepreneurship Society (TES)**.

> **Live Ticket Validator:** [**https://kum4rexh.github.io/tes-qr-entry-passes/validator.html**](https://kum4rexh.github.io/tes-qr-entry-passes/validator.html)
> **Interactive System Walkthrough:** [**https://kum4rexh.github.io/tes-qr-entry-passes/walkthrough.html**](https://kum4rexh.github.io/tes-qr-entry-passes/walkthrough.html)

## Sample Passes

<table>
  <tr>
    <td align="center" valign="top" width="33%">
      <img src="./output/passes/01_Aarav_Sharma.png" alt="Aarav Sharma Entry Pass" width="100%" />
      <br />
      <sub><code>TES26-73F6-338B</code> · Standard Name</sub>
    </td>
    <td align="center" valign="top" width="33%">
      <img src="./output/passes/02_Diya_Nair.png" alt="Diya Nair Entry Pass" width="100%" />
      <br />
      <sub><code>TES26-44DB-EBD8</code> · ECE 1st Year</sub>
    </td>
    <td align="center" valign="top" width="33%">
      <img src="./output/passes/04_Alexandria_Montgomery_Fitzpatrick_III.png" alt="Long Name Entry Pass" width="100%" />
      <br />
      <sub><code>TES26-9CC9-FFF4</code> · Long Name Auto-Fit</sub>
    </td>
  </tr>
</table>

## Features
- **Deterministic Unique Ticket IDs:** Computes `TES26-<8-char SHA-256 prefix>` from normalized `event + email`, guaranteeing every attendee gets a distinct Ticket ID that remains identical across reruns.
- **CSV Cleaning & Deduplication:** Skips blank/incomplete rows and deduplicates registrations by email (ignoring case and whitespace).
- **Responsive Name Fitting:** Scales or wraps long attendee names cleanly inside the dark-mode pass card.
- **Bonus — Dual Ticket Validator:**
  - **CLI validator (`validate_ticket.py`):** Instant terminal lookup against `output/tickets_manifest.json`.
  - **Web validator (`validator.html`):** Offline-ready HTML check-in page to verify any scanned Ticket ID.

## Quick Start

```bash
git clone https://github.com/kum4rexh/tes-qr-entry-passes.git
cd tes-qr-entry-passes
pip install -r requirements.txt
python3 generate_passes.py
```

### Validate a Scanned Ticket ID (Bonus)
* **Live in browser (no install):** Open [https://kum4rexh.github.io/tes-qr-entry-passes/validator.html](https://kum4rexh.github.io/tes-qr-entry-passes/validator.html)
* **Locally via CLI:**
```bash
python3 validate_ticket.py TES26-73F6-338B
```
Or open `validator.html` directly from your file manager to test valid and invalid Ticket IDs offline.

### Run Tests
```bash
python3 -m unittest -v
```
