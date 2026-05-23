import re
from fastapi import FastAPI, Form, Response
from fastapi.responses import HTMLResponse
from twilio.twiml.messaging_response import MessagingResponse

app = FastAPI(
    title="Sarkari Guide Agent Gateway",
    description="Localized WhatsApp/Messenger gateway prototype for Nepal vehicle tax calculations",
    version="1.0.0"
)

# ---------------------------------------------------------
# Agent Logic: sarkari_guide_agent
# ---------------------------------------------------------
def sarkari_guide_agent(body: str) -> str:
    """
    Parses user natural language queries, calculates Bagmati Province vehicle tax
    and bluebook fees, lists documents, or describes the special waiver scheme.
    """
    body_lower = body.lower().strip()
    
    # Standard greetings or guidance requests
    greetings = ["hi", "hello", "namaste", "start", "help", "guide", "sewa", "sarkari", "नमस्कार", "सेवा"]
    if any(g in body_lower for g in greetings) or not body_lower:
        return (
            "🇳🇵 *Namaste! Welcome to Sarkari Guide Agent* 🇳🇵\n\n"
            "Your automated guide for Bagmati Province, Nepal vehicle taxes and bluebook renewals.\n\n"
            "Here is how you can interact with me:\n"
            "1. *Calculate ICE Vehicle Tax*: Send your CC (e.g., '150cc bike' or '1200cc car')\n"
            "2. *Calculate EV Tax*: Send Watts or kW (e.g., '1500W EV bike' or '60kW EV car')\n"
            "3. *Required Documents*: Reply with 'documents' or 'renew bluebook'\n"
            "4. *Amnesty/Waiver Offer*: Reply with 'waiver' or 'fine waiver'\n\n"
            "Just reply with your vehicle details (e.g., *150cc bike*) to start! 🏍️🚗⚡"
        )
        
    # Required documents checklist query
    doc_keywords = ["document", "paperwork", "requirement", "renew", "kakaj", "kagajat", "checklist", "insurance", "कागजात", "नवीकरण"]
    if any(dk in body_lower for dk in doc_keywords):
        return (
            "📋 *Bagmati Province Bluebook Renewal Document Checklist* 📋\n\n"
            "To successfully renew your bluebook and clear vehicle taxes, you need to present:\n"
            "1. 📙 *Original Bluebook* (ownership book).\n"
            "2. 📄 *Active Third-Party Motor Insurance Cover Note* (renewal will not proceed without valid insurance).\n"
            "3. 🧾 *Last Year's Tax Clearance Receipt* (proof of the last paid tax).\n\n"
            "💡 *Tip*: If you have many years of unpaid taxes, check out the *Fiscal Special Waiver Scheme* (reply with 'waiver' for more details)."
        )
        
    # Fiscal waiver scheme query
    waiver_keywords = ["waiver", "amnesty", "fine", "penalty", "discount", "छूट", "chhut", "last 3 years", "pending", "old tax"]
    if any(wk in body_lower for wk in waiver_keywords):
        return (
            "🎉 *Bagmati Province FY 2082/83 Fiscal Special Waiver Scheme* 🎉\n\n"
            "The Provincial Government has introduced a major amnesty scheme for overdue taxes:\n"
            "• *The Rule*: You can clear all pending registration taxes/fees/fines by paying only for the **last three fiscal years** (FY 2080/81, FY 2081/82, and FY 2082/83).\n"
            "• *The Benefit*: All prior accumulated taxes, fees, and penalties (before FY 2080/81) are **100% waived**!\n"
            "• *Deadline*: Valid only until the end of **Jestha 2083**.\n\n"
            "💡 *Action*: Send your vehicle's engine capacity (e.g., '150cc bike') to calculate your annual rate, then multiply by 3 to estimate your waiver clearance cost!"
        )
    
    # Detect if vehicle is electric (EV)
    is_ev = any(w in body_lower for w in ["ev", "electric", "battery", "watt", "watts", "kw", "kilowatt", "kilowatts", "विद्युतीय"])
    
    # Pattern matching for capacities
    cc_match = re.search(r'(\d+)\s*(?:cc|c\.c\.)', body_lower)
    watt_match = re.search(r'(\d+)\s*(?:w|watt|watts)', body_lower)
    kw_match = re.search(r'(\d+)\s*(?:kw|kilowatt|kilowatts)', body_lower)
    
    # Standalone number pattern
    number_match = re.search(r'\b(\d+)\b', body_lower)
    
    val = None
    unit = None
    
    if cc_match:
        val = int(cc_match.group(1))
        unit = "cc"
    elif watt_match:
        val = int(watt_match.group(1))
        unit = "w"
    elif kw_match:
        val = int(kw_match.group(1))
        unit = "kw"
    elif number_match:
        val = int(number_match.group(1))
        if is_ev:
            unit = "w" if val > 500 else "kw"
        else:
            unit = "cc"
            
    # Try to guess vehicle type (Two-Wheeler vs Four-Wheeler)
    is_bike = any(w in body_lower for w in ["bike", "motorcycle", "scooter", "scooty", "two", "2", "two-wheeler", "2-wheeler", "मोटरसाइकल", "स्कुटर"])
    is_car = any(w in body_lower for w in ["car", "jeep", "van", "micro", "four", "4", "four-wheeler", "4-wheeler", "कार", "जिप"])
    
    if not is_bike and not is_car and val:
        # Infer based on standard capacity bounds
        if unit == "cc":
            if val <= 400:
                is_bike = True
            else:
                is_car = True
        elif unit == "w":
            is_bike = True
        elif unit == "kw":
            is_car = True

    if not val:
        # Return fallback help message
        return (
            "🤔 *Sarkari Guide Agent could not parse your query.*\n\n"
            "Please provide details in a recognizable format:\n"
            "• `150cc bike` or `220cc motorcycle`\n"
            "• `1200cc car` or `1500cc jeep`\n"
            "• `1500W EV bike` or `60kW electric car`\n\n"
            "Or reply `documents` for renewal checklists, or `waiver` for the tax amnesty details!"
        )
        
    # Calculate costs
    if is_ev or unit in ["w", "kw"]:
        # Electric Vehicle Calculation
        if is_car or unit == "kw":
            kw = val
            bluebook_fee = 500
            if kw <= 49:
                tax = 10000
                slab = "Up to 49 kW"
            elif kw <= 125:
                tax = 15000
                slab = "50 kW – 125 kW"
            elif kw <= 225:
                tax = 20000
                slab = "126 kW – 225 kW"
            else:
                tax = 30000
                slab = "226 kW and above"
            
            total = tax + bluebook_fee
            return (
                f"⚡ *Bagmati Province EV Four-Wheeler Tax Calc* ⚡\n\n"
                f"• *Parsed Capacity*: {kw} kW Private EV\n"
                f"• *Tax Slab*: {slab}\n\n"
                f"💰 *Cost Breakdown*:\n"
                f" - Annual Vehicle Tax: NPR {tax:,}\n"
                f" - Bluebook Renewal: NPR {bluebook_fee}\n"
                f"---------------------------------\n"
                f"🔥 *Total Annual Cost*: *NPR {total:,}*\n\n"
                f"🔔 *Note*: Valid third-party motor insurance is required before visiting the transport office for renewal!"
            )
        else:
            watts = val
            if unit == "kw":
                watts = val * 1000
            bluebook_fee = 300
            if watts <= 1000:
                tax = 1000
                slab = "Up to 1000W"
            elif watts <= 1500:
                tax = 1500
                slab = "1001W – 1500W"
            elif watts <= 2000:
                tax = 2000
                slab = "1501W – 2000W"
            else:
                tax = 3000
                slab = "2001W and above"
                
            total = tax + bluebook_fee
            return (
                f"⚡ *Bagmati Province EV Two-Wheeler Tax Calc* ⚡\n\n"
                f"• *Parsed Capacity*: {watts}W Electric Bike/Scooter\n"
                f"• *Tax Slab*: {slab}\n\n"
                f"💰 *Cost Breakdown*:\n"
                f" - Annual Vehicle Tax: NPR {tax:,}\n"
                f" - Bluebook Renewal: NPR {bluebook_fee}\n"
                f"---------------------------------\n"
                f"🔥 *Total Annual Cost*: *NPR {total:,}*\n\n"
                f"🔔 *Note*: Active third-party motor insurance is mandatory for your electric bike/scooter renewal."
            )
    else:
        # ICE Vehicle Calculation
        if is_car:
            cc = val
            bluebook_fee = 500
            if cc <= 1000:
                tax = 22000
                slab = "Up to 1000cc"
            elif cc <= 1500:
                tax = 25000
                slab = "1001cc – 1500cc"
            elif cc <= 2000:
                tax = 27000
                slab = "1501cc – 2000cc"
            elif cc <= 2500:
                tax = 37000
                slab = "2001cc – 2500cc"
            elif cc <= 2999:
                tax = 50000
                slab = "2501cc – 2999cc"
            else:
                tax = 65000
                slab = "3000cc and above"
                
            total = tax + bluebook_fee
            three_year_total = total * 3
            return (
                f"🚗 *Bagmati Province Four-Wheeler Tax Calc* 🚗\n\n"
                f"• *Parsed Capacity*: {cc}cc Private Car/Jeep/Van\n"
                f"• *Tax Slab*: {slab}\n\n"
                f"💰 *Cost Breakdown*:\n"
                f" - Annual Vehicle Tax: NPR {tax:,}\n"
                f" - Bluebook Renewal: NPR {bluebook_fee}\n"
                f"---------------------------------\n"
                f"🔥 *Total Annual Cost*: *NPR {total:,}*\n\n"
                f"💡 *Amnesty Scheme Hint*:\n"
                f"If you have outstanding taxes from many years back, pay for the last 3 years: *~NPR {three_year_total:,}* (plus standard late fees for these 3 years) and waive all older penalties entirely!"
            )
        else:
            cc = val
            bluebook_fee = 300
            if cc <= 125:
                tax = 3000
                slab = "Up to 125cc"
            elif cc <= 150:
                tax = 5000
                slab = "126cc – 150cc"
            elif cc <= 225:
                tax = 6500
                slab = "151cc – 225cc"
            elif cc <= 400:
                tax = 12000
                slab = "226cc – 400cc"
            elif cc <= 650:
                tax = 25000
                slab = "401cc – 650cc"
            else:
                tax = 35000
                slab = "651cc and above"
                
            total = tax + bluebook_fee
            three_year_total = total * 3
            return (
                f"🏍️ *Bagmati Province Two-Wheeler Tax Calc* 🏍️\n\n"
                f"• *Parsed Capacity*: {cc}cc Motorcycle/Scooter\n"
                f"• *Tax Slab*: {slab}\n\n"
                f"💰 *Cost Breakdown*:\n"
                f" - Annual Vehicle Tax: NPR {tax:,}\n"
                f" - Bluebook Renewal: NPR {bluebook_fee}\n"
                f"---------------------------------\n"
                f"🔥 *Total Annual Cost*: *NPR {total:,}*\n\n"
                f"💡 *Amnesty Scheme Hint*:\n"
                f"If your bluebook is overdue by multiple years, pay for the last 3 years: *~NPR {three_year_total:,}* (plus standard late fees for these 3 years) and completely waive all older taxes and penalties under the FY 2082/83 amnesty scheme!"
            )

# ---------------------------------------------------------
# Twilio WhatsApp Webhook Endpoint
# ---------------------------------------------------------
@app.post("/whatsapp")
async def twilio_whatsapp_webhook(
    Body: str = Form(default=""),
    From: str = Form(default="unknown")
):
    """
    POST Webhook invoked by Twilio.
    Parses request variables 'Body' and 'From' from standard Form-Data.
    Generates a valid TwiML MessagingResponse back to WhatsApp.
    """
    # 1. Process query with Sarkari Guide Agent
    response_text = sarkari_guide_agent(Body)
    
    # 2. Build Twilio TwiML response
    twiml_response = MessagingResponse()
    twiml_response.message(response_text)
    
    # 3. Return as valid XML
    return Response(
        content=str(twiml_response),
        media_type="application/xml"
    )

# ---------------------------------------------------------
# Web Portal / Interactive Live Console
# ---------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
async def live_dashboard():
    """
    A premium and modern landing page that acts as an interactive dashboard
    for the Sarkari Guide Agent Gateway prototype, showcasing active status and rates.
    """
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <meta name="description" content="Sarkari Guide Agent Gateway - A premium, localized platform for calculating vehicle taxes and tracking bluebook renewals in Bagmati Province, Nepal.">
        <title>Sarkari Guide Agent Gateway Console</title>
        <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
        <style>
            :root {
                --bg-dark: #0f172a;
                --bg-card: rgba(30, 41, 59, 0.7);
                --accent-primary: #3b82f6;
                --accent-secondary: #10b981;
                --text-main: #f8fafc;
                --text-muted: #94a3b8;
                --glow: rgba(59, 130, 246, 0.4);
                --glow-green: rgba(16, 185, 129, 0.4);
            }

            * {
                box-sizing: border-box;
                margin: 0;
                padding: 0;
            }

            body {
                background-color: var(--bg-dark);
                color: var(--text-main);
                font-family: 'Outfit', sans-serif;
                line-height: 1.6;
                padding: 2rem 1rem;
                display: flex;
                flex-direction: column;
                align-items: center;
                min-height: 100vh;
                background-image: 
                    radial-gradient(at 0% 0%, rgba(59, 130, 246, 0.15) 0px, transparent 50%),
                    radial-gradient(at 100% 100%, rgba(16, 185, 129, 0.1) 0px, transparent 50%);
            }

            header {
                text-align: center;
                margin-bottom: 2.5rem;
                max-width: 800px;
            }

            .badge {
                display: inline-flex;
                align-items: center;
                gap: 0.5rem;
                background: rgba(16, 185, 129, 0.15);
                color: var(--accent-secondary);
                padding: 0.4rem 1rem;
                border-radius: 9999px;
                font-size: 0.85rem;
                font-weight: 600;
                margin-bottom: 1rem;
                border: 1px solid rgba(16, 185, 129, 0.3);
                box-shadow: 0 0 15px var(--glow-green);
                animation: pulse 2s infinite alternate;
            }

            @keyframes pulse {
                0% { transform: scale(1); }
                100% { transform: scale(1.03); }
            }

            .dot {
                width: 8px;
                height: 8px;
                background-color: var(--accent-secondary);
                border-radius: 50%;
                box-shadow: 0 0 8px var(--accent-secondary);
            }

            h1 {
                font-size: 2.8rem;
                font-weight: 800;
                background: linear-gradient(135deg, #ffffff 30%, #93c5fd 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                margin-bottom: 0.5rem;
                letter-spacing: -0.02em;
            }

            header p {
                color: var(--text-muted);
                font-size: 1.15rem;
                font-weight: 300;
            }

            main {
                width: 100%;
                max-width: 950px;
                display: grid;
                grid-template-columns: 1.2fr 0.8fr;
                gap: 2rem;
            }

            @media(max-width: 768px) {
                main {
                    grid-template-columns: 1fr;
                }
            }

            .card {
                background: var(--bg-card);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 20px;
                padding: 2rem;
                backdrop-filter: blur(16px);
                box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
                transition: transform 0.3s ease, border-color 0.3s ease;
            }

            .card:hover {
                border-color: rgba(59, 130, 246, 0.3);
                box-shadow: 0 25px 50px rgba(59, 130, 246, 0.1);
            }

            h2 {
                font-size: 1.4rem;
                font-weight: 600;
                margin-bottom: 1.2rem;
                display: flex;
                align-items: center;
                gap: 0.5rem;
                border-bottom: 1px solid rgba(255, 255, 255, 0.05);
                padding-bottom: 0.5rem;
            }

            .form-group {
                margin-bottom: 1.2rem;
            }

            label {
                display: block;
                color: var(--text-muted);
                font-size: 0.85rem;
                font-weight: 600;
                margin-bottom: 0.4rem;
                text-transform: uppercase;
                letter-spacing: 0.05em;
            }

            input, select, textarea {
                width: 100%;
                background: rgba(15, 23, 42, 0.6);
                border: 1px solid rgba(255, 255, 255, 0.1);
                color: var(--text-main);
                border-radius: 10px;
                padding: 0.8rem 1rem;
                font-family: inherit;
                font-size: 1rem;
                outline: none;
                transition: all 0.2s ease;
            }

            input:focus, select:focus, textarea:focus {
                border-color: var(--accent-primary);
                box-shadow: 0 0 8px var(--glow);
                background: rgba(15, 23, 42, 0.9);
            }

            button {
                width: 100%;
                background: linear-gradient(135deg, var(--accent-primary), #2563eb);
                color: white;
                font-weight: 600;
                font-size: 1rem;
                border: none;
                border-radius: 10px;
                padding: 0.9rem;
                cursor: pointer;
                box-shadow: 0 10px 20px rgba(37, 99, 235, 0.3);
                transition: all 0.2s ease;
            }

            button:hover {
                transform: translateY(-2px);
                box-shadow: 0 12px 25px rgba(37, 99, 235, 0.5);
            }

            button:active {
                transform: translateY(0);
            }

            .result-title {
                margin-top: 1.5rem;
                font-size: 0.9rem;
                font-weight: 600;
                color: var(--accent-secondary);
                text-transform: uppercase;
                margin-bottom: 0.4rem;
            }

            .terminal {
                background: #020617;
                border: 1px solid rgba(255, 255, 255, 0.05);
                border-radius: 12px;
                padding: 1.2rem;
                font-family: 'JetBrains Mono', monospace;
                font-size: 0.9rem;
                color: #38bdf8;
                white-space: pre-wrap;
                word-break: break-all;
                overflow-x: auto;
                max-height: 350px;
            }

            .slab-table {
                width: 100%;
                border-collapse: collapse;
                font-size: 0.85rem;
                color: var(--text-muted);
            }

            .slab-table th, .slab-table td {
                padding: 0.6rem 0.8rem;
                text-align: left;
                border-bottom: 1px solid rgba(255, 255, 255, 0.05);
            }

            .slab-table th {
                color: var(--text-main);
                font-weight: 600;
            }

            .slab-table tr:hover td {
                color: var(--text-main);
                background-color: rgba(255, 255, 255, 0.02);
            }

            .quick-queries {
                display: flex;
                flex-wrap: wrap;
                gap: 0.5rem;
                margin-top: 0.8rem;
            }

            .quick-btn {
                background: rgba(255, 255, 255, 0.05);
                color: var(--text-main);
                border: 1px solid rgba(255, 255, 255, 0.1);
                font-size: 0.8rem;
                padding: 0.3rem 0.6rem;
                border-radius: 6px;
                cursor: pointer;
                transition: all 0.2s ease;
                width: auto;
                box-shadow: none;
            }

            .quick-btn:hover {
                background: var(--accent-primary);
                border-color: var(--accent-primary);
                transform: none;
                box-shadow: 0 4px 10px rgba(59, 130, 246, 0.3);
            }

            footer {
                margin-top: 3rem;
                color: var(--text-muted);
                font-size: 0.8rem;
                text-align: center;
                border-top: 1px solid rgba(255, 255, 255, 0.05);
                padding-top: 1.5rem;
                width: 100%;
                max-width: 950px;
            }
        </style>
    </head>
    <body>

        <header>
            <div class="badge" id="status-badge">
                <span class="dot"></span>
                <span>GATEWAY SYSTEM ONLINE</span>
            </div>
            <h1>Sarkari Guide Agent</h1>
            <p>Bagmati Province Vehicle Tax & Bluebook Renewal Live Gateway Console</p>
        </header>

        <main>
            <!-- Left Side: Interactive Gateway Simulator -->
            <section class="card" id="simulator-card">
                <h2>📱 Webhook Loop Simulator</h2>
                <form id="webhook-form" onsubmit="simulateWebhook(event)">
                    <div class="form-group">
                        <label for="input-from">Sender ID ('From' Parameter)</label>
                        <input type="text" id="input-from" value="whatsapp:+9779800000000" required>
                    </div>

                    <div class="form-group">
                        <label for="input-body">Message Body ('Body' Parameter)</label>
                        <input type="text" id="input-body" placeholder="e.g., 150cc bike, 1200cc car, documents..." value="hi" required>
                        
                        <div class="quick-queries">
                            <button type="button" class="quick-btn" onclick="setQuery('hi')">👋 Namaste / Help</button>
                            <button type="button" class="quick-btn" onclick="setQuery('150cc bike')">🏍️ 150cc Bike</button>
                            <button type="button" class="quick-btn" onclick="setQuery('1200cc car')">🚗 1200cc Car</button>
                            <button type="button" class="quick-btn" onclick="setQuery('1500W EV scooter')">⚡ 1500W EV</button>
                            <button type="button" class="quick-btn" onclick="setQuery('documents')">📋 Documents</button>
                            <button type="button" class="quick-btn" onclick="setQuery('waiver')">🎉 Waiver Scheme</button>
                        </div>
                    </div>

                    <button type="submit" id="simulate-btn">Send Message Request &rarr;</button>
                </form>

                <div class="result-title" id="terminal-title">TwiML XML Gateway Output</div>
                <div class="terminal" id="output-terminal">Send a message above to inspect the XML Response structure from the webhook.</div>
            </section>

            <!-- Right Side: Quick Reference Rates -->
            <aside style="display: flex; flex-direction: column; gap: 2rem;">
                <section class="card" id="rates-card">
                    <h2>🏍️ Two-Wheeler Rates</h2>
                    <table class="slab-table">
                        <thead>
                            <tr>
                                <th>Capacity</th>
                                <th>ICE (CC)</th>
                                <th>EV (W)</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>Low</td>
                                <td>NPR 3,000 (≤125cc)</td>
                                <td>NPR 1,000 (≤1kW)</td>
                            </tr>
                            <tr>
                                <td>Mid</td>
                                <td>NPR 5,000 (150cc)</td>
                                <td>NPR 1,500 (1.5kW)</td>
                            </tr>
                            <tr>
                                <td>High</td>
                                <td>NPR 6,500 (220cc)</td>
                                <td>NPR 2,000 (2kW)</td>
                            </tr>
                            <tr>
                                <td>Max</td>
                                <td>NPR 12,000+ (&gt;225cc)</td>
                                <td>NPR 3,000 (&gt;2kW)</td>
                            </tr>
                        </tbody>
                    </table>
                    <p style="font-size: 0.75rem; color: var(--text-muted); margin-top: 0.8rem;">*Plus NPR 300 annual bluebook renewal fee.</p>
                </section>

                <section class="card" id="four-wheeler-rates-card">
                    <h2>🚗 Four-Wheeler (Private)</h2>
                    <table class="slab-table">
                        <thead>
                            <tr>
                                <th>Capacity</th>
                                <th>ICE (CC)</th>
                                <th>EV (kW)</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>Low</td>
                                <td>NPR 22,000 (≤1L)</td>
                                <td>NPR 10,000 (≤49kW)</td>
                            </tr>
                            <tr>
                                <td>Mid</td>
                                <td>NPR 25,000 (1.5L)</td>
                                <td>NPR 15,000 (125kW)</td>
                            </tr>
                            <tr>
                                <td>High</td>
                                <td>NPR 27,000 (2L)</td>
                                <td>NPR 20,000 (225kW)</td>
                            </tr>
                            <tr>
                                <td>Max</td>
                                <td>NPR 37,000+ (&gt;2.5L)</td>
                                <td>NPR 30,000 (&gt;225kW)</td>
                            </tr>
                        </tbody>
                    </table>
                    <p style="font-size: 0.75rem; color: var(--text-muted); margin-top: 0.8rem;">*Plus NPR 500 annual bluebook renewal fee.</p>
                </section>
            </aside>
        </main>

        <footer>
            <p>Sarkari Guide Agent Gateway Engine &bull; Built with FastAPI, Twilio TwiML, & Python</p>
            <p style="margin-top: 0.4rem; color: rgba(255,255,255,0.2);">Designed for Bagmati Transport Office Digital Assistant System &copy; 2026</p>
        </footer>

        <script>
            function setQuery(query) {
                document.getElementById('input-body').value = query;
                document.getElementById('webhook-form').dispatchEvent(new Event('submit'));
            }

            async function simulateWebhook(event) {
                event.preventDefault();
                const fromVal = document.getElementById('input-from').value;
                const bodyVal = document.getElementById('input-body').value;
                const terminal = document.getElementById('output-terminal');
                
                terminal.innerHTML = "Processing Gateway Loop...";
                terminal.style.color = "#a855f7";

                try {
                    const formData = new URLSearchParams();
                    formData.append('From', fromVal);
                    formData.append('Body', bodyVal);

                    const response = await fetch('/whatsapp', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/x-www-form-urlencoded'
                        },
                        body: formData
                    });

                    const xmlText = await response.text();
                    
                    // Format XML nicely for screen
                    let formattedXml = xmlText.replace(/</g, "&lt;").replace(/>/g, "&gt;");
                    terminal.innerHTML = formattedXml;
                    terminal.style.color = "#38bdf8";
                } catch (err) {
                    terminal.innerHTML = "Error simulating Twilio Webhook: " + err.message;
                    terminal.style.color = "#ef4444";
                }
            }

            // Fire initial request on load
            window.addEventListener('DOMContentLoaded', () => {
                document.getElementById('webhook-form').dispatchEvent(new Event('submit'));
            });
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)
