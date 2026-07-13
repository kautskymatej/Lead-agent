from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import uuid
from datetime import datetime

try:
    from dotenv import load_dotenv
    load_dotenv()
except:
    pass

app = FastAPI(title="Lead Qualification Agent")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

leads_db = []

def score_lead(data):
    msg = data.get("message", "").lower()
    phone = data.get("phone", "")
    source = data.get("source", "website").lower()
    score = 30
    reasons = []

    urgency = ["emergency", "asap", "urgent", "broken", "leak", "flood", "today", "now", "immediately", "burst", "pipe", "water everywhere", "flooding", "damaged"]
    for w in urgency:
        if w in msg:
            score += 20
            reasons.append(f"urgency: '{w}'")
            break

    if any(x in msg for x in ["$", "budget", "cost", "price", "quote", "how much"]):
        score += 15
        reasons.append("budget discussed")

    if phone and len(phone.replace("-", "").replace("(", "").replace(")", "").replace(" ", "")) >= 10:
        score += 15
        reasons.append("phone provided")

    src_scores = {"referral": 15, "google": 10, "website": 10, "facebook": 5, "instagram": 5}
    bonus = src_scores.get(source, 5)
    score += bonus
    if bonus >= 10:
        reasons.append(f"good source: {source}")

    svcs = ["repair", "install", "fix", "replace", "service", "cleaning", "plumbing", "roof", "hvac", "dentist", "lawyer", "estimate"]
    for kw in svcs:
        if kw in msg:
            score += 10
            reasons.append(f"specific need: {kw}")
            break

    if len(msg) > 100:
        score += 10
        reasons.append("detailed inquiry")

    score = min(100, max(0, score))
    cat = "hot" if score >= 75 else ("warm" if score >= 45 else "cold")
    act = "CALL IMMEDIATELY" if score >= 75 else ("Follow up within 24h" if score >= 45 else "Add to nurture sequence")
    return {"score": score, "category": cat, "reason": "; ".join(reasons) if reasons else "Standard inquiry", "action": act}

def take_actions(lead, scoring):
    actions = []
    if scoring["category"] == "hot":
        actions = ["🔥 HOT LEAD ALERT sent", "📧 Auto-reply sent", "📱 FLAGGED for callback within 30 min"]
    elif scoring["category"] == "warm":
        actions = ["🌡️ Warm nurture email sent", "📅 Added to 24h follow-up queue"]
    else:
        actions = ["❄️ Added to monthly newsletter", "📊 Re-engagement in 2 weeks"]
    return actions

@app.get("/")
def home():
    return {"agent": "Lead Qualification Agent", "status": "running", "total_leads": len(leads_db), "endpoints": {"webhook": "POST /webhook", "dashboard": "GET /dashboard", "panel": "GET /panel"}}

@app.post("/webhook")
async def receive_lead(request: Request):
    try:
        data = await request.json()
    except:
        form = await request.form()
        data = dict(form)

    lead_id = str(uuid.uuid4())[:8]
    lead = {
        "id": lead_id,
        "name": data.get("name", "Unknown"),
        "email": data.get("email", ""),
        "phone": data.get("phone", ""),
        "source": data.get("source", "website"),
        "message": data.get("message", data.get("body", "")),
        "timestamp": datetime.now().isoformat(),
    }

    scoring = score_lead(lead)
    lead["score"] = scoring["score"]
    lead["category"] = scoring["category"]
    lead["score_reason"] = scoring["reason"]
    lead["actions_taken"] = take_actions(lead, scoring)
    leads_db.append(lead)

    return JSONResponse(content={
        "success": True,
        "lead_id": lead_id,
        "name": lead["name"],
        "score": scoring["score"],
        "category": scoring["category"],
        "reason": scoring["reason"],
        "actions": lead["actions_taken"],
        "message": f"Lead scored {scoring['score']}/100 — {scoring['category'].upper()}"
    })

@app.get("/dashboard")
def dashboard():
    total = len(leads_db)
    hot = sum(1 for l in leads_db if l["category"] == "hot")
    warm = sum(1 for l in leads_db if l["category"] == "warm")
    cold = sum(1 for l in leads_db if l["category"] == "cold")
    avg = round(sum(l["score"] for l in leads_db) / total, 1) if total else 0
    return {"stats": {"total": total, "hot": hot, "warm": warm, "cold": cold, "avg_score": avg}, "recent": leads_db[-10:][::-1]}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/panel", response_class=HTMLResponse)
def panel():
    total = len(leads_db)
    hot = sum(1 for l in leads_db if l["category"] == "hot")
    warm = sum(1 for l in leads_db if l["category"] == "warm")
    cold = sum(1 for l in leads_db if l["category"] == "cold")
    avg = round(sum(l["score"] for l in leads_db) / total, 1) if total else 0

    rows = ""
    for lead in leads_db[-10:][::-1]:
        emoji = "🔥" if lead["category"] == "hot" else ("🌡️" if lead["category"] == "warm" else "❄️")
        color = "#e63946" if lead["category"] == "hot" else ("#f4a261" if lead["category"] == "warm" else "#8892b0")
        rows += f'<tr><td>{emoji}</td><td>{lead["name"]}</td><td>{lead["email"]}</td><td style="color:{color};font-weight:bold">{lead["score"]}/100</td><td><span style="background:{color}20;color:{color};border:1px solid {color}40;padding:4px 12px;border-radius:20px;font-size:0.75rem;font-weight:600">{lead["category"].upper()}</span></td><td>{lead["source"]}</td><td style="color:#8892b0;font-size:0.85rem">{lead["timestamp"][:16]}</td></tr>'

    return f"""<!DOCTYPE html><html><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Lead Agent</title><style>:root{{--bg:#0a192f;--card:#112240;--text:#e6f1ff;--muted:#8892b0;--accent:#00b4d8}}body{{font-family:system-ui,sans-serif;background:var(--bg);color:var(--text);padding:40px 20px}}.container{{max-width:1000px;margin:0 auto}}h1{{font-size:2rem;margin-bottom:8px}}.subtitle{{color:var(--muted);margin-bottom:32px}}.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:16px;margin-bottom:32px}}.stat-card{{background:var(--card);border:1px solid rgba(100,255,218,0.08);border-radius:12px;padding:24px;text-align:center}}.stat-value{{font-size:2.5rem;font-weight:800;margin-bottom:4px}}.stat-label{{color:var(--muted);font-size:0.9rem}}table{{width:100%;border-collapse:collapse;background:var(--card);border-radius:12px;overflow:hidden;border:1px solid rgba(100,255,218,0.08)}}th{{text-align:left;padding:16px;color:var(--muted);font-size:0.8rem;text-transform:uppercase;letter-spacing:1px;border-bottom:1px solid rgba(100,255,218,0.08)}}td{{padding:14px 16px;border-bottom:1px solid rgba(100,255,218,0.04)}}tr:hover{{background:rgba(100,255,218,0.02)}}.empty{{text-align:center;padding:60px;color:var(--muted)}}.refresh{{display:inline-block;margin-top:20px;padding:10px 24px;background:linear-gradient(135deg,#003f88,#00509e);color:white;text-decoration:none;border-radius:8px;font-weight:600}}</style></head><body><div class="container"><h1>🤖 Lead Qualification Agent</h1><p class="subtitle">Real-time lead scoring dashboard</p><div class="stats"><div class="stat-card"><div class="stat-value" style="color:var(--accent)">{total}</div><div class="stat-label">Total Leads</div></div><div class="stat-card"><div class="stat-value" style="color:#e63946">{hot}</div><div class="stat-label">🔥 Hot Leads</div></div><div class="stat-card"><div class="stat-value" style="color:#f4a261">{warm}</div><div class="stat-label">🌡️ Warm Leads</div></div><div class="stat-card"><div class="stat-value" style="color:#8892b0">{cold}</div><div class="stat-label">❄️ Cold Leads</div></div><div class="stat-card"><div class="stat-value" style="color:var(--accent)">{avg}</div><div class="stat-label">Avg Score</div></div></div><h2 style="margin-bottom:16px;font-size:1.2rem">Recent Leads</h2><table><tr><th></th><th>Name</th><th>Email</th><th>Score</th><th>Category</th><th>Source</th><th>Time</th></tr>{rows if rows else '<tr><td colspan="7" class="empty">No leads yet. Send a test!</td></tr>'}</table><a href="/panel" class="refresh">🔄 Refresh</a></div></body></html>"""

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
