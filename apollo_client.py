"""
apollo_client.py — Apollo.io company enrichment + Groq AI contact generation.

Working endpoints (free plan):
  Company search : POST https://api.apollo.io/api/v1/organizations/search  [200 OK]

Contact discovery uses Groq AI (Apollo people search requires paid plan).
"""

import os
import time
import requests
from rich.console import Console
from companies import TARGET_COMPANIES
from outreach import generate_contacts

console = Console()

APOLLO_BASE_URL = "https://api.apollo.io/api/v1"

PERSON_TITLES = [
    "Founder", "CTO", "VP Engineering", "Product Manager",
    "Growth Lead", "Head of Product", "Co-Founder", "Engineering Manager",
]


def _apollo_key() -> str:
    return os.getenv("APOLLO_API_KEY", "").strip()


def _apollo_available() -> bool:
    return bool(_apollo_key())


def _post(endpoint: str, payload: dict) -> dict:
    key = _apollo_key()
    resp = requests.post(
        f"{APOLLO_BASE_URL}{endpoint}",
        json={**payload, "api_key": key},
        headers={"Content-Type": "application/json", "X-Api-Key": key},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()


def search_company(company_name: str) -> dict:
    """
    POST /organizations/search — returns enriched company dict.
    Returns empty dict on failure; caller merges with hardcoded baseline.
    """
    if not _apollo_available():
        return {}
    try:
        data = _post(
            "/organizations/search",
            {"q_organization_name": company_name, "page": 1, "per_page": 1},
        )
        orgs = data.get("organizations") or []
        if not orgs:
            return {}
        org = orgs[0]
        return {
            "name": org.get("name", company_name),
            "website": org.get("website_url", ""),
            "industry": org.get("industry", ""),
            "size": str(org.get("estimated_num_employees", "") or ""),
            "description": org.get("short_description") or org.get("seo_description") or "",
            "linkedin_url": org.get("linkedin_url", ""),
            "country": org.get("country", ""),
        }
    except Exception:
        return {}


def discover_all_accounts() -> list[dict]:
    """
    Loop through all 10 target companies:
      1. Enrich company data via Apollo /organizations/search
      2. Generate contacts via Groq AI
    Returns list of { company: {...}, contacts: [...] }.
    """
    if not _apollo_available():
        console.print("[yellow]APOLLO_API_KEY not set — skipping company enrichment[/yellow]")

    results = []
    for idx, target in enumerate(TARGET_COMPANIES):
        company_name = target["name"]
        console.print(f"\n[cyan]>> [{idx + 1}/3] {company_name}[/cyan]")

        # Step 1: Company enrichment from Apollo
        apollo_data = search_company(company_name)
        merged = {**target, **{k: v for k, v in apollo_data.items() if v}}
        if apollo_data:
            console.print(f"  [green]+ Apollo: company enriched[/green]")
        time.sleep(1)

        # Step 2: Contacts via Groq AI
        console.print(f"  [dim]-> Generating contacts with Groq ...[/dim]")
        contacts = generate_contacts(merged)
        console.print(f"  [green]+ Groq: {len(contacts)} contact(s) generated[/green]")

        results.append({"company": merged, "contacts": contacts})

    return results