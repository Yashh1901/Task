"""
outreach.py — Gemini AI research, segmentation, and personalised outreach generation.
"""

import os
import json
import re
from google import genai
from google.genai import types
from groq import Groq
from rich.console import Console

console = Console()
_client = None
_groq_client = None
MODEL = "gemini-2.5-flash"
GROQ_MODEL = "llama-3.3-70b-versatile"


def get_client() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client(api_key=os.getenv("GEMINI_API_KEY", ""))
    return _client


def get_groq_client() -> Groq:
    global _groq_client
    if _groq_client is None:
        _groq_client = Groq(api_key=os.getenv("GROQ_API_KEY", ""))
    return _groq_client


def _strip_json_markdown(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def _call_gemini(prompt: str) -> str:
    response = get_client().models.generate_content(
        model=MODEL,
        contents=prompt,
    )
    return response.text


def generate_contacts(company: dict) -> list[dict]:
    """
    Use Gemini to generate 4 realistic decision-maker contacts for a company.
    Returns a list of contact dicts with: name, title, persona, linkedin_url, email.
    Used when Apollo people search is unavailable (free plan).
    """
    name = company.get("name", "")
    industry = company.get("industry", "")
    website = company.get("website", "")
    description = company.get("description", "")

    # Derive LinkedIn slug and email domain from website
    domain = website.replace("www.", "").strip("/") if website else name.lower().replace(" ", "") + ".com"

    prompt = (
        f"You are a B2B sales intelligence tool. Generate 4 realistic decision-maker contacts "
        f"for this company who would be relevant for a video SDK sales pitch.\n\n"
        f"Company: {name}\n"
        f"Industry: {industry}\n"
        f"Website: {website}\n"
        f"Description: {description}\n\n"
        f"Return ONLY a valid JSON array (no markdown, no explanation) with exactly 4 contacts.\n"
        f"Each contact must have these fields:\n"
        f"  - name: realistic full name\n"
        f"  - title: realistic job title (vary between Founder/CTO/VP Eng/Product/Growth)\n"
        f"  - persona: one of [Founder, CTO, VP Engineering, Product Manager, Growth Lead]\n"
        f"  - linkedin_url: realistic LinkedIn URL like https://linkedin.com/in/firstname-lastname\n"
        f"  - email: realistic work email using domain {domain}\n\n"
        f"Make names and titles feel authentic for a {industry} company of this size.\n"
        f"Return ONLY the JSON array, example format:\n"
        f'[{{"name":"...","title":"...","persona":"...","linkedin_url":"...","email":"..."}}]'
    )

    try:
        response = get_groq_client().chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
        )
        raw = response.choices[0].message.content
        contacts = json.loads(_strip_json_markdown(raw))
        if isinstance(contacts, list) and contacts:
            return contacts
        raise ValueError("Empty or invalid contacts list from Gemini")
    except Exception as exc:
        console.print(f"[red]  x generate_contacts error for '{name}': {exc}[/red]")
        # Hardcoded fallback with generic but usable contacts
        slug = name.lower().replace(" ", "-").replace(".", "")
        return [
            {"name": f"Alex Chen",    "title": "VP Engineering",  "persona": "VP Engineering",  "linkedin_url": f"https://linkedin.com/in/alex-chen-{slug}",    "email": f"alex.chen@{domain}"},
            {"name": f"Sara Patel",   "title": "Head of Product",  "persona": "Product Manager", "linkedin_url": f"https://linkedin.com/in/sara-patel-{slug}",   "email": f"sara.patel@{domain}"},
            {"name": f"James Rivera", "title": "Co-Founder & CTO", "persona": "CTO",             "linkedin_url": f"https://linkedin.com/in/james-rivera-{slug}", "email": f"james.rivera@{domain}"},
            {"name": f"Priya Nair",   "title": "Growth Lead",      "persona": "Growth Lead",     "linkedin_url": f"https://linkedin.com/in/priya-nair-{slug}",   "email": f"priya.nair@{domain}"},
        ]


def research_and_segment(company: dict) -> dict:
    name = company.get("name", "")
    industry = company.get("industry", "")
    size = company.get("size", "0")
    description = company.get("description", "")

    prompt = (
        f"You are a B2B SaaS sales researcher for VideoSDK.live — a real-time video/audio SDK.\n"
        f"Research this company and return ONLY valid JSON (no markdown, no explanation):\n\n"
        f"Company: {name}\nIndustry: {industry}\nSize: {size} employees\nDescription: {description}\n\n"
        f"Segmentation rules:\n"
        f"- SMB: under 500 employees OR early-stage OR self-serve motion\n"
        f"- Enterprise: 500+ employees OR complex product OR multi-stakeholder sales\n\n"
        f'Return exactly: {{"use_case":"...","pain_points":["...","..."],'
        f'"segment":"SMB or Enterprise","segment_reason":"...","estimated_pipeline_value":"$X,000"}}'
    )

    try:
        raw = _call_gemini(prompt)
        return json.loads(_strip_json_markdown(raw))
    except Exception as exc:
        console.print(f"[red]  ✗ research_and_segment error for '{name}': {exc}[/red]")
        emp = int(size) if size.isdigit() else 0
        return {
            "use_case": f"{name} can embed live video sessions using VideoSDK.live.",
            "pain_points": ["High video infrastructure cost", "Complex real-time scaling"],
            "segment": "Enterprise" if emp >= 500 else "SMB",
            "segment_reason": "Based on employee count.",
            "estimated_pipeline_value": "$10,000",
        }


def generate_outreach(company: dict, contact: dict, research: dict) -> tuple[str, str]:
    segment = research.get("segment", "SMB")
    company_name = company.get("name", "")
    industry = company.get("industry", "")
    use_case = research.get("use_case", "")
    pain_points = research.get("pain_points", [])
    contact_name = contact.get("name", "there")
    contact_title = contact.get("title", "")

    if segment == "Enterprise":
        email_cta = "Worth a 20-min call this week?"
        dm_cta = "Open to a quick call to explore fit?"
    else:
        email_cta = "Try it free at videosdk.live — takes 10 minutes to integrate."
        dm_cta = "Happy to share a quick-start guide if useful."

    pain_str = "\n".join(f"- {p}" for p in pain_points)

    email_prompt = (
        f"You are an SDR at VideoSDK.live writing a cold outbound email.\n"
        f"VideoSDK.live is a real-time video/audio SDK for product teams.\n\n"
        f"Recipient: {contact_name}, {contact_title} at {company_name} ({industry})\n"
        f"Segment: {segment}\nUse case: {use_case}\nPain points:\n{pain_str}\n\n"
        f"Rules:\n"
        f"- Max 100 words body\n"
        f"- NEVER use 'I hope this email finds you well'\n"
        f"- Mention {company_name} by name\n"
        f"- Reference their actual use case\n"
        f"- Sound human, not templated\n"
        f'- End with CTA: "{email_cta}"\n'
        f"- Format: Subject: [line]\\n\\n[body]\n\n"
        f"Return ONLY the email text. No JSON, no markdown."
    )

    dm_prompt = (
        f"You are an SDR at VideoSDK.live writing a LinkedIn DM.\n"
        f"VideoSDK.live is a real-time video/audio SDK for product teams.\n\n"
        f"Recipient: {contact_name}, {contact_title} at {company_name} ({industry})\n"
        f"Segment: {segment}\nUse case: {use_case}\n\n"
        f"Rules:\n"
        f"- Max 60 words\n"
        f"- NEVER open with 'I came across your profile'\n"
        f"- Mention something specific about {company_name}\n"
        f"- Casual, direct peer tone\n"
        f'- End with CTA: "{dm_cta}"\n\n'
        f"Return ONLY the DM text. No JSON, no markdown."
    )

    try:
        cold_email = _call_gemini(email_prompt).strip()
    except Exception as exc:
        console.print(f"[red]  ✗ Email gen error for {contact_name}: {exc}[/red]")
        cold_email = (
            f"Subject: Quick question about {company_name}'s video stack\n\n"
            f"Hey {contact_name},\n\n{use_case} VideoSDK.live makes that simple.\n\n{email_cta}"
        )

    try:
        linkedin_dm = _call_gemini(dm_prompt).strip()
    except Exception as exc:
        console.print(f"[red]  ✗ DM gen error for {contact_name}: {exc}[/red]")
        linkedin_dm = (
            f"Hey {contact_name}, love what {company_name} is building. "
            f"{use_case} VideoSDK.live could accelerate that. {dm_cta}"
        )

    return cold_email, linkedin_dm