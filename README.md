# AI GTM SDR Pipeline — VideoSDK.live

An AI-powered outbound sales pipeline that automates the full GTM workflow — from account discovery to personalised outreach — for [VideoSDK.live](https://videosdk.live).

## What It Does

- 🔍 **Discovers** companies via the Apollo.io API and generates contacts via Groq AI
- 🤖 **Researches & segments** each account using Gemini 2.5 Flash (SMB vs Enterprise)
- ✉️ **Generates** personalised cold emails and LinkedIn DMs tailored to each contact's persona
- 📊 **Outputs** a structured `pipeline.json` and a beautiful dark-theme interactive HTML dashboard
- ⚡ **Single command** — no databases, no Docker, no user input required

---

## Tech Stack

| Layer | Tool |
|-------|------|
| Language | Python 3.10+ |
| Account Discovery | [Apollo.io REST API](https://apollo.io) |
| Contact Generation | [Groq (Llama 3)](https://groq.com/) |
| AI Research & Outreach | [Google Gemini 2.5 Flash](https://ai.google.dev) |
| Terminal UI | [Rich](https://github.com/Textualize/rich) |
| HTTP | requests |
| Config | python-dotenv |

---

## Setup

### 1. Install dependencies

```bash
uv venv
.venv\Scripts\activate
uv pip install -r requirements.txt
```

### 2. Configure API keys

Edit `.env` and add your keys:

```env
GEMINI_API_KEY=your_gemini_api_key_here
APOLLO_API_KEY=your_apollo_api_key_here
GROQ_API_KEY=your_groq_api_key_here
```

- **Gemini API key** → [Google AI Studio](https://aistudio.google.com/app/apikey)
- **Apollo API key** → [Apollo.io Settings → API](https://app.apollo.io/#/settings/integrations/api)
- **Groq API key** → [Groq Console](https://console.groq.com/keys)

### 3. Run the pipeline

```bash
python main.py
```

### 4. View outputs

| File | Description |
|------|-------------|
| `output/pipeline.json` | Full structured pipeline data |
| `output/dashboard.html` | Open in browser — interactive dark-theme dashboard |

---

## GTM Segmentation Logic

| Signal | SMB | Enterprise |
|--------|-----|------------|
| **Employee count** | < 500 | 500+ |
| **Stage** | Early-stage / seed | Growth / scale |
| **Motion** | Self-serve / PLG | Multi-stakeholder / sales-led |
| **Outreach CTA** | "Try it free — 10 min to integrate" | "Worth a 20-min call this week?" |
| **Pipeline value** | $5,000 – $15,000 | $20,000 – $50,000+ |

---

## Sample Output

```json
{
  "company": "Outschool",
  "industry": "Edtech",
  "website": "outschool.com",
  "segment": "SMB",
  "segment_reason": "300 employees, self-serve creator motion",
  "use_case": "Outschool can embed VideoSDK.live to power live class video sessions between teachers and students.",
  "pain_points": ["High cost of third-party video APIs", "Latency issues during peak class times"],
  "estimated_pipeline_value": "$12,000",
  "contacts": [
    {
      "name": "Jane Smith",
      "title": "VP Engineering",
      "persona": "VP Engineering",
      "linkedin_url": "https://linkedin.com/in/...",
      "cold_email": "Subject: Live classes at Outschool — quick question\n\n...",
      "linkedin_dm": "Hey Jane, Outschool's live class format is exactly where VideoSDK.live shines..."
    }
  ]
}
```

---

## Project Structure

```
ai-gtm-sdr/
├── main.py           # Pipeline orchestrator
├── apollo_client.py  # Apollo.io account + contact discovery
├── outreach.py       # Gemini AI research, segmentation, outreach
├── dashboard.py      # HTML dashboard generator
├── companies.py      # Hardcoded target companies list
├── .env              # API keys (never commit this)
├── requirements.txt
└── output/
    ├── pipeline.json
    └── dashboard.html
```
