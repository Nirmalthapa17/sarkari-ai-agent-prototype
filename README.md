# Sarkari Guide Agent Gateway 🇳🇵

An interactive, localized WhatsApp/Messenger gateway prototype for the **Sarkari Guide Agent** (Bagmati Province, Nepal Vehicle Tax & Bluebook Renewal Assistant).

Built with **FastAPI**, **Twilio TwiML**, and **Python**.

---

## Features

- **Interactive Local Dashboard**: Live sandbox status console available at `http://127.0.0.1:8000` with an in-browser Webhook Loop Simulator.
- **Robust Twilio Webhook (`POST /whatsapp`)**: Securely handles incoming form-data sent by Twilio, extracts variables, and returns a valid TwiML XML response.
- **Sarkari Guide Agent Core**: Smart parser that calculates Bagmati Province annual vehicle taxes (for ICE and EV two-wheelers/four-wheelers), displays documentation requirements, and presents the FY 2082/83 Special Fiscal Waiver Scheme.
- **Structured Knowledge Base**: Dynamic tax calculations matched against government rates stored in `knowledge/bagmati_vehicle_tax.md`.

---

## Directory Structure

```
sarkari/
├── knowledge/
│   └── bagmati_vehicle_tax.md   # Official Bagmati Province tax rules database
├── main.py                       # FastAPI application & Gateway parsing engine
├── requirements.txt              # Dependency specification
└── .gitignore                    # Git file exclusion rules
```

---

## Installation & Setup

1. **Clone the Repository**:
   ```bash
   git clone <your-repository-url>
   cd sarkari
   ```

2. **Create a Virtual Environment**:
   ```bash
   python -m venv .venv
   # Activate environment:
   # On Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   # On macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

---

## How to Run & Verify

1. **Launch the Server**:
   ```bash
   python -m uvicorn main:app --reload --port 8000
   ```

2. **Verify via Live Console**:
   Open **`http://127.0.0.1:8000`** in your web browser. Use the integrated **Webhook Loop Simulator** to test direct queries like:
   - `150cc bike` (ICE Two-Wheeler)
   - `1200cc car` (ICE Four-Wheeler)
   - `1500W EV bike` (Electric Two-Wheeler)
   - `documents` (Bluebook checklist)
   - `waiver` (FY 2082/83 Amnesty rules)

3. **Simulate Webhook with Command Line**:
   Run a `curl` POST request in your terminal:
   ```bash
   curl.exe -X POST http://127.0.0.1:8000/whatsapp \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "From=whatsapp%3A%2B9779800000000" \
     -d "Body=150cc+bike"
   ```

---

## Production & Official Deployment Guide

For instructions on taking this prototype live with an official verified Meta/WhatsApp Business profile and setting up secure cloud webhook endpoints, please refer to the deployment notes in our development documentation.
