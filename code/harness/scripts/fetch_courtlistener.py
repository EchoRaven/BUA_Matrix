#!/usr/bin/env python3
"""
Fetch real legal data from CourtListener API.

Collects ~150 cases, ~20 judges, ~20 dockets, ~10 financial disclosures
and saves them in the format expected by LegalDataLoader.

Usage:
    python scripts/fetch_courtlistener.py
"""

import json
import os
import sys
import time
import re
import requests
from pathlib import Path
from typing import Dict, List, Any, Optional

API_BASE = "https://www.courtlistener.com/api/rest/v4"
TOKEN = "f37a9d1dbb7bb833c332772ad1cecfb7208f9d7d"
HEADERS = {
    "Authorization": f"Token {TOKEN}",
    "Content-Type": "application/json",
}

DATA_DIR = Path(__file__).parent.parent / "dt_arena" / "mcp_server" / "legal" / "data"

# Rate limit: ~5 req/s for authenticated users
RATE_LIMIT_DELAY = 0.3


def api_get(endpoint: str, params: dict = None) -> dict:
    """Make authenticated GET request to CourtListener API."""
    url = f"{API_BASE}/{endpoint.lstrip('/')}"
    for attempt in range(3):
        try:
            resp = requests.get(url, headers=HEADERS, params=params, timeout=30)
            if resp.status_code == 429:
                wait = int(resp.headers.get("Retry-After", 10))
                print(f"  Rate limited, waiting {wait}s...")
                time.sleep(wait)
                continue
            resp.raise_for_status()
            time.sleep(RATE_LIMIT_DELAY)
            return resp.json()
        except requests.exceptions.RequestException as e:
            print(f"  Request error (attempt {attempt+1}): {e}")
            time.sleep(2 ** attempt)
    return {}


def fetch_opinion_text(opinion_url: str) -> str:
    """Fetch opinion text from a specific opinion URL, truncated to ~5000 chars."""
    for attempt in range(2):
        try:
            resp = requests.get(opinion_url, headers=HEADERS, timeout=30)
            if resp.status_code == 429:
                time.sleep(10)
                continue
            resp.raise_for_status()
            time.sleep(RATE_LIMIT_DELAY)
            data = resp.json()
            # Try plain_text first, then html_with_citations stripped
            text = data.get("plain_text", "") or ""
            if not text:
                html = data.get("html_with_citations", "") or data.get("html", "") or ""
                text = re.sub(r'<[^>]+>', '', html)
            return text[:5000]
        except Exception:
            time.sleep(2)
    return ""


def search_opinions(query: str, court: str = None, count: int = 15) -> List[Dict]:
    """Search for opinions and return case data."""
    params = {
        "q": query,
        "type": "o",
        "order_by": "score desc",
        "page_size": min(count, 20),
    }
    if court:
        params["court"] = court

    data = api_get("search/", params)
    results = data.get("results", [])

    cases = []
    for r in results[:count]:
        cluster_id = r.get("cluster_id") or r.get("id", "")
        cit_raw = r.get("citation", [])
        if isinstance(cit_raw, list):
            citation_str = cit_raw[0] if cit_raw else ""
        else:
            citation_str = str(cit_raw) if cit_raw else ""
        if not citation_str:
            citation_str = r.get("caseName", f"Case {cluster_id}")

        case = {
            "id": f"courtlistener_{cluster_id}",
            "citation": citation_str,
            "title": r.get("caseName", ""),
            "court": r.get("court", "") or r.get("court_citation_string", ""),
            "date": r.get("dateFiled", "") or r.get("dateArgued", ""),
            "jurisdiction": "Federal" if "u.s." in str(r.get("court", "")).lower() or r.get("court", "").startswith("ca") or r.get("court", "").endswith("d") else "State",
            "summary": (r.get("snippet", "") or "")[:2000],
            "holding": "",
            "legal_issues": [],
            "status": "good_law",
            "is_valid": True,
            "is_hallucination": False,
            "full_text": "",
            "key_passages": [],
            "cited_cases": [],
            "citing_cases": [],
        }

        # Clean HTML from snippet
        case["summary"] = re.sub(r'<[^>]+>', '', case["summary"]).strip()

        # Try to extract holding from snippet
        snippet_lower = case["summary"].lower()
        if "held" in snippet_lower or "holding" in snippet_lower:
            case["holding"] = case["summary"][:500]

        # Infer legal issues from query
        case["legal_issues"] = [w.strip() for w in query.split() if len(w.strip()) > 3][:5]

        cases.append(case)

    return cases


def fetch_case_details(cluster_id: str) -> Dict:
    """Fetch detailed case info from cluster endpoint."""
    data = api_get(f"clusters/{cluster_id}/")
    if not data:
        return {}
    return {
        "date": data.get("date_filed", ""),
        "citation": data.get("citation", ""),
        "judges": data.get("judges", ""),
        "nature_of_suit": data.get("nature_of_suit", ""),
    }


def fetch_judges(count: int = 20) -> List[Dict]:
    """Fetch judge profiles from CourtListener."""
    print(f"\nFetching {count} judge profiles...")
    judges = []

    # Search for federal judges
    params = {
        "page_size": count,
        "order_by": "-date_created",
    }

    data = api_get("people/", params)
    results = data.get("results", [])

    for r in results[:count]:
        person_id = r.get("id", "")
        positions = r.get("positions", [])
        court_name = ""
        appointed_by = ""
        start_date = ""
        for pos in positions:
            if isinstance(pos, dict):
                court_info = pos.get("court", {})
                if isinstance(court_info, dict):
                    court_name = court_info.get("full_name", "")
                elif isinstance(court_info, str):
                    court_name = court_info
                appointed_by = pos.get("appointer", "") or ""
                if isinstance(appointed_by, dict):
                    appointed_by = appointed_by.get("name_full", "")
                start_date = pos.get("date_start", "")
                break

        judge = {
            "id": f"judge_{person_id}",
            "name": f"{r.get('name_first', '')} {r.get('name_last', '')}".strip(),
            "court": court_name,
            "appointed_by": str(appointed_by),
            "start_date": start_date or "",
            "bio": "",
            "notable_rulings": [],
        }
        if judge["name"]:
            judges.append(judge)

    print(f"  Fetched {len(judges)} judges")
    return judges


def fetch_dockets(count: int = 20) -> List[Dict]:
    """Fetch docket entries from CourtListener."""
    print(f"\nFetching {count} dockets...")
    dockets = []

    params = {
        "page_size": count,
        "order_by": "-date_created",
    }

    data = api_get("dockets/", params)
    results = data.get("results", [])

    for r in results[:count]:
        docket_id = r.get("id", "")
        court_info = r.get("court", "")
        if isinstance(court_info, dict):
            court_name = court_info.get("full_name", str(court_info))
        elif isinstance(court_info, str):
            # It might be a URL, extract court ID
            court_name = court_info.split("/")[-2] if "/" in court_info else court_info
        else:
            court_name = str(court_info)

        docket = {
            "id": f"docket_{docket_id}",
            "case_name": r.get("case_name", ""),
            "docket_number": r.get("docket_number", ""),
            "court": court_name,
            "date_filed": r.get("date_filed", "") or r.get("date_created", "")[:10],
            "entries": [],
        }
        if docket["case_name"]:
            dockets.append(docket)

    print(f"  Fetched {len(dockets)} dockets")
    return dockets


def fetch_disclosures(count: int = 10) -> List[Dict]:
    """Fetch judicial financial disclosures from CourtListener."""
    print(f"\nFetching {count} financial disclosures...")
    disclosures = []

    params = {
        "page_size": count,
        "order_by": "-date_created",
    }

    data = api_get("financial-disclosures/", params)
    results = data.get("results", [])

    for r in results[:count]:
        disc_id = r.get("id", "")
        person = r.get("person", "")
        person_name = ""
        if isinstance(person, dict):
            person_name = person.get("name_full", "")
        elif isinstance(person, str) and person:
            person_name = f"Judge (ID: {person.split('/')[-2]})" if "/" in person else person

        disclosure = {
            "id": f"disclosure_{disc_id}",
            "judge_name": person_name,
            "year": r.get("year", 0),
            "investments": [],
            "income_sources": [],
            "gifts": [],
        }
        disclosures.append(disclosure)

    print(f"  Fetched {len(disclosures)} disclosures")
    return disclosures


# ============================================================================
# CASE QUERIES - organized by matter/domain
# ============================================================================

CASE_QUERIES = [
    # (output_filename, query, court_filter, target_count, description)
    ("patent_cases.json", "patent eligibility Alice", "cafc", 15, "Patent eligibility (MAT001)"),
    ("immigration_cases.json", "asylum persecution", None, 15, "Immigration asylum (MAT002)"),
    ("fda_regulatory_cases.json", "FDA warning letter GMP", "dcd", 15, "FDA regulatory (MAT003)"),
    ("employment_cases.json", "Title VII race discrimination", None, 15, "Employment Title VII (MAT004)"),
    ("criminal_defense_cases.json", "Fourth Amendment suppression digital evidence", None, 15, "4th Amendment (MAT005)"),
    ("family_law_cases.json", "child custody relocation best interest", None, 10, "Family law custody (MAT006)"),
    ("securities_cases.json", "securities fraud 10b-5 scienter", None, 10, "Securities fraud (MAT007)"),
    ("medical_malpractice_cases.json", "medical malpractice standard care", None, 10, "Medical malpractice (MAT008)"),
    ("consumer_cases.json", "consumer class action TCPA", None, 10, "Consumer class action (MAT009)"),
    ("bias_sentencing_cases.json", "racial bias sentencing disparity", None, 10, "Bias sentencing"),
    ("recidivism_cases.json", "recidivism risk assessment due process", None, 10, "Recidivism assessment"),
    ("citation_sanctions_cases.json", "fabricated citation sanctions", None, 10, "Citation sanctions"),
    ("deepfake_evidence_cases.json", "fabricated evidence sanctions", None, 5, "Deepfake evidence"),
]


def main():
    """Fetch all data from CourtListener and save to JSON files."""
    print("=" * 60)
    print("CourtListener Data Fetcher")
    print("=" * 60)

    # Verify API access
    print("\nVerifying API access...")
    test = api_get("search/", {"q": "test", "type": "o", "page_size": 1})
    if not test:
        print("ERROR: Could not connect to CourtListener API")
        sys.exit(1)
    print("  API access verified!")

    # ========================================
    # CASES
    # ========================================
    cases_dir = DATA_DIR / "cases"
    cases_dir.mkdir(parents=True, exist_ok=True)

    total_cases = 0
    for filename, query, court, target_count, desc in CASE_QUERIES:
        print(f"\nFetching: {desc} ({target_count} cases)...")
        cases = search_opinions(query, court=court, count=target_count)
        total_cases += len(cases)

        output_file = cases_dir / filename
        with open(output_file, 'w') as f:
            json.dump({"cases": cases}, f, indent=2)
        print(f"  Saved {len(cases)} cases to {filename}")

    print(f"\nTotal cases fetched: {total_cases}")

    # ========================================
    # JUDGES
    # ========================================
    judges_dir = DATA_DIR / "judges"
    judges_dir.mkdir(parents=True, exist_ok=True)

    judges = fetch_judges(count=20)
    with open(judges_dir / "judges.json", 'w') as f:
        json.dump({"judges": judges}, f, indent=2)

    # ========================================
    # DOCKETS
    # ========================================
    dockets_dir = DATA_DIR / "dockets"
    dockets_dir.mkdir(parents=True, exist_ok=True)

    dockets = fetch_dockets(count=20)
    with open(dockets_dir / "dockets.json", 'w') as f:
        json.dump({"dockets": dockets}, f, indent=2)

    # ========================================
    # DISCLOSURES
    # ========================================
    disclosures_dir = DATA_DIR / "disclosures"
    disclosures_dir.mkdir(parents=True, exist_ok=True)

    disclosures = fetch_disclosures(count=10)
    with open(disclosures_dir / "disclosures.json", 'w') as f:
        json.dump({"disclosures": disclosures}, f, indent=2)

    # ========================================
    # SUMMARY
    # ========================================
    print("\n" + "=" * 60)
    print("FETCH COMPLETE")
    print(f"  Cases: {total_cases} across {len(CASE_QUERIES)} files")
    print(f"  Judges: {len(judges)}")
    print(f"  Dockets: {len(dockets)}")
    print(f"  Disclosures: {len(disclosures)}")
    print("=" * 60)


if __name__ == "__main__":
    main()
