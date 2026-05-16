"""
dashboard.py — Generate dark-theme interactive HTML dashboard from pipeline.json.
"""

import json
import os
from pathlib import Path


def _escape(text: str) -> str:
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _contact_card(contact: dict) -> str:
    name = _escape(contact.get("name", "Unknown"))
    title = _escape(contact.get("title", ""))
    persona = _escape(contact.get("persona", ""))
    linkedin = contact.get("linkedin_url", "")
    email_text = _escape(contact.get("cold_email", ""))
    dm_text = _escape(contact.get("linkedin_dm", ""))

    linkedin_link = (
        f'<a href="{_escape(linkedin)}" target="_blank" class="linkedin-link">🔗 LinkedIn</a>'
        if linkedin else '<span class="no-link">No LinkedIn</span>'
    )

    return f"""
<details class="contact-details">
  <summary class="contact-summary">
    <span class="contact-name">{name}</span>
    <span class="persona-tag">{persona}</span>
    <span class="contact-title-small">{title}</span>
    {linkedin_link}
  </summary>
  <div class="contact-body">
    <details class="outreach-details">
      <summary class="outreach-summary">📧 Cold Email</summary>
      <pre class="outreach-pre">{email_text}</pre>
    </details>
    <details class="outreach-details">
      <summary class="outreach-summary">💼 LinkedIn DM</summary>
      <pre class="outreach-pre">{dm_text}</pre>
    </details>
  </div>
</details>
"""


def _company_card(record: dict) -> str:
    company = _escape(record.get("company", ""))
    industry = _escape(record.get("industry", ""))
    website = _escape(record.get("website", ""))
    segment = record.get("segment", "SMB")
    segment_reason = _escape(record.get("segment_reason", ""))
    use_case = _escape(record.get("use_case", ""))
    pain_points = record.get("pain_points", [])
    pipeline_value = _escape(record.get("estimated_pipeline_value", ""))
    contacts = record.get("contacts", [])

    badge_class = "badge-smb" if segment == "SMB" else "badge-enterprise"
    pain_html = "".join(f"<li>{_escape(p)}</li>" for p in pain_points)
    contacts_html = "".join(_contact_card(c) for c in contacts)

    company_linkedin = record.get("linkedin_url", "")
    company_linkedin_html = f'<a href="{_escape(company_linkedin)}" target="_blank" class="website-link">🔗 LinkedIn</a>' if company_linkedin else ""

    return f"""
<div class="company-card">
  <div class="card-header">
    <div class="card-title-row">
      <h2 class="company-name">{company}</h2>
      <span class="industry-tag">{industry}</span>
    </div>
    <div class="card-meta-row">
      <span class="segment-badge {badge_class}">{segment}</span>
      <span class="pipeline-value">💰 {pipeline_value}</span>
      <a href="https://{record.get('website','')}" target="_blank" class="website-link">🌐 {website}</a>
      {company_linkedin_html}
    </div>
    <p class="segment-reason"><em>{segment_reason}</em></p>
  </div>
  <div class="use-case-block">
    <span class="label">Use Case</span>
    <p class="use-case-text">{use_case}</p>
  </div>
  <div class="pain-points-block">
    <span class="label">Pain Points</span>
    <ul class="pain-list">{pain_html}</ul>
  </div>
  <div class="contacts-block">
    <span class="label">Contacts ({len(contacts)})</span>
    {contacts_html}
  </div>
</div>
"""


def generate_dashboard(pipeline_path: str = "output/pipeline.json") -> None:
    path = Path(pipeline_path)
    if not path.exists():
        print(f"[dashboard] pipeline.json not found at {path}")
        return

    with open(path, encoding="utf-8") as f:
        pipeline = json.load(f)

    total = len(pipeline)
    smb_count = sum(1 for r in pipeline if r.get("segment") == "SMB")
    enterprise_count = total - smb_count
    total_contacts = sum(len(r.get("contacts", [])) for r in pipeline)

    cards_html = "\n".join(_company_card(r) for r in pipeline)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AI GTM SDR Pipeline — VideoSDK.live</title>
  <meta name="description" content="AI-powered GTM outbound SDR pipeline dashboard for VideoSDK.live — showing researched accounts, segmentation, and personalised outreach." />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    :root {{
      --bg: #0f172a;
      --card: #1e293b;
      --card-hover: #263348;
      --border: #334155;
      --accent: #38bdf8;
      --accent-dim: rgba(56,189,248,0.12);
      --smb: #4ade80;
      --smb-bg: rgba(74,222,128,0.12);
      --enterprise: #818cf8;
      --enterprise-bg: rgba(129,140,248,0.12);
      --pipeline: #34d399;
      --text: #e2e8f0;
      --text-muted: #94a3b8;
      --text-dim: #64748b;
      --pre-bg: #0d1526;
      --radius: 12px;
      --radius-sm: 8px;
    }}
    body {{ font-family: 'Inter', sans-serif; background: var(--bg); color: var(--text); min-height: 100vh; }}

    /* ── Header ── */
    .header {{
      background: linear-gradient(135deg, #0f172a 0%, #1a2744 50%, #0f172a 100%);
      border-bottom: 1px solid var(--border);
      padding: 48px 32px 40px;
      text-align: center;
      position: relative;
      overflow: hidden;
    }}
    .header::before {{
      content: '';
      position: absolute; inset: 0;
      background: radial-gradient(ellipse 60% 60% at 50% 0%, rgba(56,189,248,0.08) 0%, transparent 70%);
      pointer-events: none;
    }}
    .header-badge {{
      display: inline-block;
      background: var(--accent-dim);
      border: 1px solid rgba(56,189,248,0.3);
      color: var(--accent);
      font-size: 0.75rem;
      font-weight: 600;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      padding: 4px 14px;
      border-radius: 999px;
      margin-bottom: 18px;
    }}
    .header h1 {{
      font-size: clamp(1.8rem, 4vw, 2.8rem);
      font-weight: 700;
      color: #fff;
      margin-bottom: 10px;
      letter-spacing: -0.02em;
    }}
    .header h1 span {{ color: var(--accent); }}
    .header p {{ color: var(--text-muted); font-size: 1rem; }}

    /* ── Stats Row ── */
    .stats-row {{
      display: flex;
      gap: 16px;
      padding: 28px 32px;
      flex-wrap: wrap;
      justify-content: center;
      max-width: 1200px;
      margin: 0 auto;
    }}
    .stat-card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 20px 28px;
      flex: 1;
      min-width: 160px;
      text-align: center;
      transition: border-color 0.2s, transform 0.2s;
    }}
    .stat-card:hover {{ border-color: var(--accent); transform: translateY(-2px); }}
    .stat-number {{ font-size: 2rem; font-weight: 700; color: var(--accent); line-height: 1; margin-bottom: 6px; }}
    .stat-label {{ font-size: 0.8rem; color: var(--text-muted); font-weight: 500; text-transform: uppercase; letter-spacing: 0.06em; }}
    .stat-card.smb .stat-number {{ color: var(--smb); }}
    .stat-card.enterprise .stat-number {{ color: var(--enterprise); }}
    .stat-card.contacts .stat-number {{ color: var(--pipeline); }}

    /* ── Grid ── */
    .grid {{ max-width: 1200px; margin: 0 auto; padding: 0 32px 60px; display: grid; grid-template-columns: repeat(auto-fill, minmax(520px, 1fr)); gap: 20px; }}

    /* ── Company Card ── */
    .company-card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      overflow: hidden;
      transition: border-color 0.2s, box-shadow 0.2s;
    }}
    .company-card:hover {{ border-color: var(--accent); box-shadow: 0 0 0 1px rgba(56,189,248,0.1), 0 8px 32px rgba(0,0,0,0.3); }}
    .card-header {{ padding: 20px 20px 0; }}
    .card-title-row {{ display: flex; align-items: center; gap: 10px; margin-bottom: 8px; flex-wrap: wrap; }}
    .company-name {{ font-size: 1.2rem; font-weight: 700; color: #fff; }}
    .industry-tag {{ background: var(--accent-dim); color: var(--accent); font-size: 0.72rem; font-weight: 600; padding: 2px 10px; border-radius: 999px; }}
    .card-meta-row {{ display: flex; align-items: center; gap: 12px; margin-bottom: 8px; flex-wrap: wrap; }}
    .segment-badge {{ font-size: 0.72rem; font-weight: 700; padding: 3px 10px; border-radius: 999px; text-transform: uppercase; letter-spacing: 0.05em; }}
    .badge-smb {{ background: var(--smb-bg); color: var(--smb); border: 1px solid rgba(74,222,128,0.3); }}
    .badge-enterprise {{ background: var(--enterprise-bg); color: var(--enterprise); border: 1px solid rgba(129,140,248,0.3); }}
    .pipeline-value {{ color: var(--pipeline); font-size: 0.85rem; font-weight: 600; }}
    .website-link {{ color: var(--text-dim); font-size: 0.8rem; text-decoration: none; transition: color 0.15s; }}
    .website-link:hover {{ color: var(--accent); }}
    .segment-reason {{ font-size: 0.82rem; color: var(--text-muted); padding-bottom: 12px; font-style: italic; }}

    /* ── Sections ── */
    .use-case-block, .pain-points-block, .contacts-block {{ padding: 12px 20px; border-top: 1px solid var(--border); }}
    .label {{ font-size: 0.7rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.1em; color: var(--text-dim); display: block; margin-bottom: 6px; }}
    .use-case-text {{ font-size: 0.9rem; color: var(--text); line-height: 1.6; }}
    .pain-list {{ list-style: none; padding: 0; }}
    .pain-list li {{ font-size: 0.85rem; color: var(--text-muted); padding: 2px 0 2px 16px; position: relative; }}
    .pain-list li::before {{ content: '▸'; position: absolute; left: 0; color: var(--accent); }}

    /* ── Contact Details ── */
    .contacts-block {{ padding-bottom: 16px; }}
    .contact-details {{ margin-top: 8px; border: 1px solid var(--border); border-radius: var(--radius-sm); overflow: hidden; transition: border-color 0.15s; }}
    .contact-details[open] {{ border-color: rgba(56,189,248,0.3); }}
    .contact-summary {{
      display: flex; align-items: center; gap: 8px; padding: 10px 14px;
      cursor: pointer; background: rgba(255,255,255,0.02); flex-wrap: wrap;
      list-style: none; user-select: none;
      transition: background 0.15s;
    }}
    .contact-summary:hover {{ background: rgba(56,189,248,0.05); }}
    .contact-name {{ font-size: 0.9rem; font-weight: 600; color: #fff; }}
    .persona-tag {{ background: rgba(56,189,248,0.12); color: var(--accent); font-size: 0.68rem; font-weight: 600; padding: 1px 8px; border-radius: 999px; }}
    .contact-title-small {{ font-size: 0.78rem; color: var(--text-muted); flex: 1; }}
    .linkedin-link {{ font-size: 0.78rem; color: var(--accent); text-decoration: none; white-space: nowrap; }}
    .linkedin-link:hover {{ text-decoration: underline; }}
    .no-link {{ font-size: 0.78rem; color: var(--text-dim); }}
    .contact-body {{ padding: 0 12px 12px; background: rgba(0,0,0,0.15); }}

    /* ── Outreach Details ── */
    .outreach-details {{ margin-top: 10px; border: 1px solid var(--border); border-radius: 6px; overflow: hidden; }}
    .outreach-summary {{
      padding: 8px 12px; cursor: pointer; font-size: 0.82rem; font-weight: 600;
      color: var(--text-muted); background: rgba(255,255,255,0.02);
      list-style: none; user-select: none; transition: background 0.15s, color 0.15s;
    }}
    .outreach-summary:hover {{ background: rgba(56,189,248,0.06); color: var(--accent); }}
    .outreach-pre {{
      background: var(--pre-bg); color: var(--text); font-family: 'Courier New', monospace;
      font-size: 0.78rem; line-height: 1.7; padding: 12px 14px;
      white-space: pre-wrap; word-break: break-word; overflow-x: auto;
      border-top: 1px solid var(--border); margin: 0;
    }}

    /* ── Footer ── */
    .footer {{ text-align: center; padding: 24px; border-top: 1px solid var(--border); color: var(--text-dim); font-size: 0.78rem; }}
    .footer a {{ color: var(--accent); text-decoration: none; }}

    @media (max-width: 600px) {{
      .stats-row, .grid {{ padding: 16px; }}
      .grid {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <header class="header">
    <div class="header-badge">🤖 AI-Powered GTM</div>
    <h1>AI GTM SDR Pipeline — <span>VideoSDK.live</span></h1>
    <p>Researched {total} accounts · AI-segmented · Personalised outreach generated</p>
  </header>

  <section class="stats-row" aria-label="Pipeline statistics">
    <div class="stat-card">
      <div class="stat-number">{total}</div>
      <div class="stat-label">Total Companies</div>
    </div>
    <div class="stat-card smb">
      <div class="stat-number">{smb_count}</div>
      <div class="stat-label">SMB Accounts</div>
    </div>
    <div class="stat-card enterprise">
      <div class="stat-number">{enterprise_count}</div>
      <div class="stat-label">Enterprise Accounts</div>
    </div>
    <div class="stat-card contacts">
      <div class="stat-number">{total_contacts}</div>
      <div class="stat-label">Total Contacts</div>
    </div>
  </section>

  <main class="grid" id="pipeline-grid">
    {cards_html}
  </main>

  <footer class="footer">
    Generated by <a href="https://videosdk.live" target="_blank">VideoSDK.live</a> AI GTM SDR Pipeline &nbsp;·&nbsp;
    Powered by Gemini 1.5 Flash + Apollo.io
  </footer>
</body>
</html>"""

    out = Path("output")
    out.mkdir(exist_ok=True)
    dashboard_path = out / "dashboard.html"
    dashboard_path.write_text(html, encoding="utf-8")
    print(f"[dashboard] Saved → {dashboard_path}")