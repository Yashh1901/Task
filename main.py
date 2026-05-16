"""
main.py — Orchestrates the full AI GTM SDR pipeline for VideoSDK.live.

Run:
    python main.py
"""

import os
import sys
import json
from pathlib import Path

# Force UTF-8 output on Windows so Rich emoji render correctly
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8":
    sys.stderr.reconfigure(encoding="utf-8")

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.table import Table
from rich import box

from apollo_client import discover_all_accounts
from outreach import research_and_segment, generate_outreach
from dashboard import generate_dashboard

# ── Bootstrap ──────────────────────────────────────────────────────────────
load_dotenv()

if not os.getenv("GEMINI_API_KEY", "").strip():
    raise EnvironmentError("GEMINI_API_KEY is not set in .env")

if not os.getenv("GROQ_API_KEY", "").strip():
    raise EnvironmentError("GROQ_API_KEY is not set in .env")

console = Console()
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)
PIPELINE_PATH = OUTPUT_DIR / "pipeline.json"


# ── Helpers ────────────────────────────────────────────────────────────────

def _print_banner() -> None:
    console.print(
        Panel.fit(
            "[bold cyan]AI GTM SDR Pipeline[/bold cyan]\n"
            "[dim]VideoSDK.live — Powered by Gemini 2.5 Flash, Groq & Apollo.io[/dim]",
            border_style="cyan",
            padding=(1, 4),
        )
    )


def _print_summary(pipeline: list[dict]) -> None:
    smb = sum(1 for r in pipeline if r.get("segment") == "SMB")
    ent = len(pipeline) - smb
    contacts = sum(len(r.get("contacts", [])) for r in pipeline)

    table = Table(
        box=box.ROUNDED,
        border_style="dim",
        show_header=True,
        header_style="bold cyan",
    )
    table.add_column("Metric", style="bold white")
    table.add_column("Value", style="cyan", justify="right")

    table.add_row("Companies processed", str(len(pipeline)))
    table.add_row("SMB accounts", str(smb))
    table.add_row("Enterprise accounts", str(ent))
    table.add_row("Total contacts", str(contacts))
    table.add_row("Pipeline JSON", str(PIPELINE_PATH))
    table.add_row("Dashboard HTML", "output/dashboard.html")

    console.print()
    console.print(Panel(table, title="[bold green]Pipeline Complete[/bold green]", border_style="green"))


# ── Main ───────────────────────────────────────────────────────────────────

def main() -> None:
    _print_banner()

    # Step 1: Discover accounts via Apollo
    console.print("\n[bold yellow]Step 1/3 — Discovering accounts via Apollo.io ...[/bold yellow]")
    accounts = discover_all_accounts()
    console.print(f"[green]Discovered {len(accounts)} accounts[/green]")

    # Step 2: Research, segment, and generate outreach
    console.print("\n[bold yellow]Step 2/3 — Researching + generating outreach with Gemini & Groq ...[/bold yellow]")

    pipeline: list[dict] = []

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
        transient=False,
    ) as progress:
        task = progress.add_task("Processing companies ...", total=len(accounts))

        for account in accounts:
            raw_company = account.get("company", {})
            contacts_raw = account.get("contacts", [])
            company_name = raw_company.get("name", "Unknown")

            progress.update(task, description=f"[cyan]{company_name}[/cyan]")

            try:
                # 2a — Research & segment
                console.print(f"  [dim]-> Researching {company_name} ...[/dim]")
                research = research_and_segment(raw_company)

                # 2b — Generate outreach per contact (skip if no Apollo contacts)
                enriched_contacts: list[dict] = []
                if not contacts_raw:
                    console.print(f"  [yellow]! No contacts from Apollo for {company_name} — skipping outreach[/yellow]")
                else:
                    for contact in contacts_raw:
                        contact_name = contact.get("name", "?")
                        console.print(f"    [dim]-> Outreach for {contact_name} ...[/dim]")
                        try:
                            cold_email, linkedin_dm = generate_outreach(raw_company, contact, research)
                        except Exception as exc:
                            console.print(f"[red]    x Outreach error ({contact_name}): {exc}[/red]")
                            cold_email, linkedin_dm = "", ""

                        enriched_contacts.append(
                            {
                                "name": contact.get("name", ""),
                                "title": contact.get("title", ""),
                                "persona": contact.get("persona", ""),
                                "linkedin_url": contact.get("linkedin_url", ""),
                                "cold_email": cold_email,
                                "linkedin_dm": linkedin_dm,
                            }
                        )

                # 2c — Build company record
                record = {
                    "company": company_name,
                    "industry": raw_company.get("industry", ""),
                    "website": raw_company.get("website", ""),
                    "linkedin_url": raw_company.get("linkedin_url", ""),
                    "segment": research.get("segment", "SMB"),
                    "segment_reason": research.get("segment_reason", ""),
                    "use_case": research.get("use_case", ""),
                    "pain_points": research.get("pain_points", []),
                    "estimated_pipeline_value": research.get("estimated_pipeline_value", ""),
                    "contacts": enriched_contacts,
                }
                pipeline.append(record)
                console.print(
                    f"  [green]OK {company_name}[/green] — "
                    f"[bold]{research.get('segment')}[/bold] | "
                    f"{research.get('estimated_pipeline_value')} | "
                    f"{len(enriched_contacts)} contact(s)"
                )

            except Exception as exc:
                console.print(f"[red]  x Failed for {company_name}: {exc}[/red]")

            progress.advance(task)

    # Step 3: Save outputs
    console.print("\n[bold yellow]Step 3/3 — Saving outputs ...[/bold yellow]")

    PIPELINE_PATH.write_text(
        json.dumps(pipeline, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    console.print(f"[green]pipeline.json saved -> {PIPELINE_PATH}[/green]")

    generate_dashboard(str(PIPELINE_PATH))
    console.print("[green]dashboard.html generated -> output/dashboard.html[/green]")

    _print_summary(pipeline)


if __name__ == "__main__":
    main()