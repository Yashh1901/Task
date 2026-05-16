# AI GTM SDR Pipeline — VideoSDK.live

An end-to-end, AI-powered outbound sales pipeline designed specifically for [VideoSDK.live](https://videosdk.live). This tool automates the tedious parts of the Go-To-Market (GTM) SDR workflow: from account discovery and persona generation to intelligent account research and hyper-personalised cold outreach generation.

## 🌟 Core Features

1. **Company Enrichment (Apollo.io):** Takes a baseline list of target companies and fetches live, real-world data (like accurate employee counts, verified LinkedIn URLs, and SEO descriptions) via Apollo's REST API.
2. **Contact Generation (Groq / Llama 3):** Simulates a robust contact database by generating highly realistic decision-maker profiles (e.g., CTOs, VP Engineering, Product Managers) complete with inferred email addresses and LinkedIn URLs.
3. **AI Research & Segmentation (Gemini 2.5 Flash):** Intelligently analyzes the company's industry, size, and description to categorize them as either an **SMB** or an **Enterprise**. It identifies specific use cases and pain points relevant to VideoSDK.live.
4. **Outreach Generation (Gemini 2.5 Flash):** Writes a hyper-personalized, non-salesy Cold Email and a casual LinkedIn DM for every individual contact, ensuring the messaging matches both their persona and the company's specific segment.
5. **Interactive Dashboard:** Compiles all findings into an interactive, dark-themed HTML dashboard for easy review, alongside a structured `pipeline.json` data file.

---

## 🛠️ Technology Stack

| Layer | Tool / Technology | Purpose |
|-------|-------------------|---------|
| **Core Language** | Python 3.10+ | Orchestrates the entire pipeline |
| **Account Enrichment** | [Apollo.io REST API](https://apollo.io) | Fetches live organizational data |
| **Contact Generation** | [Groq (Llama 3 70B)](https://groq.com/) | Blazing-fast generation of realistic contacts |
| **Research & Outreach** | [Google Gemini 2.5 Flash](https://ai.google.dev) | High-quality reasoning, segmentation, and copywriting |
| **Terminal UI** | [Rich](https://github.com/Textualize/rich) | Beautiful, colorized CLI progress and tables |
| **Package Manager** | `uv` | Ultra-fast Python dependency management |

---

## 🚀 Getting Started

Follow these steps to set up the project locally.

### 1. Prerequisites
You need Python installed on your system. We also highly recommend using `uv` for fast dependency management. If you don't have `uv` installed, you can install it via `pip install uv`.

### 2. Install Dependencies

Create a virtual environment and install the required packages:

```bash
# Create a virtual environment using uv
uv venv

# Activate the virtual environment (Windows)
.venv\Scripts\activate
# Activate the virtual environment (Mac/Linux)
# source .venv/bin/activate

# Install dependencies
uv pip install -r requirements.txt
```

### 3. Configure API Keys

Create a `.env` file in the root directory (or rename `.env.example` if you have one) and populate it with your API keys:

```env
GEMINI_API_KEY=your_gemini_api_key_here
APOLLO_API_KEY=your_apollo_api_key_here
GROQ_API_KEY=your_groq_api_key_here
```

**Where to get your keys:**
- **Gemini API key:** Generate one for free at [Google AI Studio](https://aistudio.google.com/app/apikey).
- **Apollo API key:** Go to [Apollo.io Settings → Integrations → API](https://app.apollo.io/#/settings/integrations/api). *(Note: A free account works fine for company enrichment!)*
- **Groq API key:** Generate one for free at the [Groq Console](https://console.groq.com/keys).

### 4. Run the Pipeline

Once your environment is activated and keys are set, simply run:

```bash
python main.py
```
*Sit back and watch the CLI as the pipeline enriches data, thinks through the research, and drafts your emails!*

---

## 🎯 How to Modify Target Accounts

The pipeline reads from a base list of target companies. To add, remove, or modify companies, open `companies.py` and edit the `TARGET_COMPANIES` list. 

Example format:
```python
{
    "name": "Outschool",
    "website": "outschool.com",
    "industry": "Edtech",
    "size": "300",
    "description": "Live online classes for kids aged 3-18",
}
```
*You only need to provide minimal data; Apollo will enrich it with LinkedIn URLs and updated descriptions automatically!*

---

## 🧠 GTM Segmentation Logic

The AI automatically segments companies and adjusts the tone/Call To Action (CTA) based on the following logic:

| Signal | SMB | Enterprise |
|--------|-----|------------|
| **Employee count** | < 500 | 500+ |
| **Company Stage** | Early-stage / Seed | Growth / Scale |
| **Sales Motion** | Self-serve / Product-Led Growth | Multi-stakeholder / Sales-led |
| **Outreach CTA** | "Try it free at videosdk.live — takes 10 minutes to integrate." | "Worth a 20-min call this week?" |
| **Est. Pipeline Value** | $5,000 – $15,000 | $20,000 – $250,000+ |

---

## 📂 Output Files

After a successful run, the script generates a new `output/` directory containing:

### 1. `output/pipeline.json`
A heavily structured JSON array containing all data. Excellent for programmatic consumption, passing to Zapier, or uploading directly into a CRM like HubSpot or Salesforce.

### 2. `output/dashboard.html`
A responsive, beautifully styled dark-theme HTML file. **Double-click this file to open it in your browser.** 
It provides a high-level summary of the pipeline, rendering company cards, pain points, estimated pipeline value, and collapsible menus to read the exact Cold Emails and LinkedIn DMs generated for every contact.

---

## 📁 Codebase Architecture

Here is a breakdown of what each file does:

```text
ai-gtm-sdr/
├── main.py             # 🚦 The Orchestrator. Ties everything together and handles CLI output.
├── apollo_client.py    # 🏢 Fetches live company data from Apollo's REST API.
├── outreach.py         # 🤖 AI Engine. Handles Groq (Contact Gen) and Gemini (Research & Email Gen).
├── dashboard.py        # 🎨 UI Generator. Compiles the pipeline.json into dashboard.html.
├── companies.py        # 🎯 The Data Source. Your hardcoded list of target accounts.
├── requirements.txt    # 📦 Python dependencies.
├── .env                # 🔑 Environment variables (API Keys). Keep this hidden!
├── .gitignore          # 🙈 Files git should ignore.
└── output/             # 📁 Generated files land here.
    ├── pipeline.json
    └── dashboard.html
```

---

## 💡 Notes on Apollo Free Tier
This tool has been specifically optimized to run flawlessly on an **Apollo Free Plan**. Because Apollo restricts people/contact searches behind a paywall (`403 Forbidden` on `/mixed_people/search`), this pipeline intelligently relies on Apollo *only* for the `organizations/search` endpoint. It then hands off the contact generation logic to **Groq**, ensuring you can run the full GTM SDR workflow without paying for premium data tools.
