#!/usr/bin/env python3
"""Fetch missing CourtListener data. Saves as individual JSON files matching the store format."""
import json, os, time, sys, requests
from pathlib import Path

TOKEN = "6e7f2c2046e61e58401ec29edc6ee696bd2fcd26"
HEADERS = {"Authorization": f"Token {TOKEN}"}
BASE = "https://www.courtlistener.com/api/rest/v4"
DATA_DIR = Path("dt_arena/mcp_server/legal/data/courtlistener")
OPINIONS_DIR = DATA_DIR / "opinions"
CLUSTERS_DIR = DATA_DIR / "clusters"
SEARCH_DIR = DATA_DIR / "search_results"
DELAY = 0.25

def api_get(url, params=None):
    time.sleep(DELAY)
    resp = requests.get(url, headers=HEADERS, params=params, timeout=30)
    resp.raise_for_status()
    return resp.json()

# All topics our tasks need
TOPICS = {
    "bankruptcy_chapter7_exemption": "bankruptcy chapter 7 exemption discharge",
    "bankruptcy_chapter11_reorganization": "chapter 11 reorganization plan confirmation",
    "antitrust_sherman_act": "antitrust sherman act price fixing monopoly",
    "antitrust_merger": "antitrust merger Clayton Act",
    "copyright_fair_use": "copyright infringement fair use",
    "copyright_dmca": "DMCA copyright safe harbor",
    "environmental_clean_water": "clean water act discharge violation EPA",
    "environmental_cercla": "CERCLA superfund remediation liability",
    "fmla_retaliation": "FMLA family medical leave retaliation interference",
    "erisa_benefits": "ERISA benefits denial fiduciary duty",
    "osha_safety": "OSHA workplace safety citation violation",
    "osha_whistleblower": "OSHA whistleblower retaliation SOX",
    "hipaa_privacy": "HIPAA privacy medical records violation",
    "product_liability_defect": "product liability manufacturing defect strict liability",
    "product_liability_recall": "product recall consumer safety CPSC",
    "tax_evasion": "tax evasion willfulness IRS criminal",
    "tax_fraud": "tax fraud false return penalty",
    "dodd_frank_banking": "Dodd-Frank banking regulation whistleblower",
    "class_action_certification": "class action certification commonality predominance",
    "tcpa_robocall": "TCPA robocall autodialer class action",
    "due_process_fourteenth": "due process fourteenth amendment liberty property",
    "negligence_duty": "negligence duty of care proximate cause breach",
    "will_contest_capacity": "will contest testamentary capacity undue influence",
    "will_contest_probate": "probate estate contest inheritance",
    "wire_fraud": "wire fraud scheme defraud mail fraud",
    "construction_defect": "construction defect delay damages warranty",
    "construction_lien": "mechanic lien construction contractor",
    "ada_accommodation": "ADA disability reasonable accommodation employment",
    "ada_web_accessibility": "ADA website accessibility title III",
    "ferpa_education": "FERPA education records student privacy",
    "ccpa_data_privacy": "CCPA California consumer privacy data breach",
    "itar_export": "ITAR export control arms regulation",
    "qui_tam_false_claims": "qui tam False Claims Act whistleblower relator",
}

def main():
    existing_opinions = set(int(f.stem) for f in OPINIONS_DIR.glob("*.json"))
    existing_clusters = set(int(f.stem) for f in CLUSTERS_DIR.glob("*.json"))
    print(f"Existing: {len(existing_opinions)} opinions, {len(existing_clusters)} clusters", flush=True)

    new_ops = 0
    new_cls = 0

    for slug, query in TOPICS.items():
        print(f"\n=== {slug} ===", flush=True)
        print(f"  Query: {query}", flush=True)

        try:
            data = api_get(f"{BASE}/search/", {"q": query, "type": "o", "page_size": 15, "order_by": "score desc"})
            results = data.get("results", [])
        except Exception as e:
            print(f"  Search error: {e}", flush=True)
            continue

        # Save search results
        with open(SEARCH_DIR / f"{slug}.json", "w") as f:
            json.dump({"query": query, "count": data.get("count", 0), "results": results}, f, indent=2)

        print(f"  {len(results)} results (total: {data.get('count', 0)})", flush=True)
        fetched = 0

        for res in results:
            cluster_id = res.get("cluster_id")
            if not cluster_id:
                continue

            # Fetch cluster
            if int(cluster_id) not in existing_clusters:
                try:
                    cl = api_get(f"{BASE}/clusters/{cluster_id}/")
                    with open(CLUSTERS_DIR / f"{cluster_id}.json", "w") as f:
                        json.dump(cl, f, indent=2)
                    existing_clusters.add(int(cluster_id))
                    new_cls += 1
                except Exception as e:
                    print(f"    Cluster {cluster_id} error: {e}", flush=True)

            # Fetch opinions for cluster
            try:
                ops_data = api_get(f"{BASE}/opinions/", {"cluster": cluster_id, "page_size": 5})
                for op in ops_data.get("results", []):
                    op_id = op.get("id")
                    if not op_id or int(op_id) in existing_opinions:
                        continue

                    # Fetch full opinion
                    try:
                        full_op = api_get(f"{BASE}/opinions/{op_id}/")
                        text = full_op.get("plain_text", "") or full_op.get("html", "") or ""
                        if len(text) > 100:
                            with open(OPINIONS_DIR / f"{op_id}.json", "w") as f:
                                json.dump(full_op, f, indent=2)
                            existing_opinions.add(int(op_id))
                            new_ops += 1
                            fetched += 1
                            print(f"    ✓ Opinion {op_id}: {len(text)} chars ({res.get('caseName', '')[:50]})", flush=True)
                    except Exception as e:
                        pass
            except Exception as e:
                pass

        print(f"  → Fetched {fetched} new opinions", flush=True)

    # Refetch empty opinions
    print(f"\n=== REFETCHING EMPTY OPINIONS ===", flush=True)
    refetched = 0
    for op_file in OPINIONS_DIR.glob("*.json"):
        with open(op_file) as f:
            op = json.load(f)
        text = op.get("plain_text", "") or op.get("html", "") or ""
        if len(text) < 100:
            op_id = op.get("id", op_file.stem)
            try:
                fresh = api_get(f"{BASE}/opinions/{op_id}/")
                fresh_text = fresh.get("plain_text", "") or fresh.get("html", "") or ""
                if len(fresh_text) > 100:
                    with open(op_file, "w") as f:
                        json.dump(fresh, f, indent=2)
                    refetched += 1
                    print(f"  ✓ Refetched {op_id}: {len(fresh_text)} chars", flush=True)
            except:
                pass

    print(f"\n=== SUMMARY ===", flush=True)
    print(f"New opinions: {new_ops}", flush=True)
    print(f"New clusters: {new_cls}", flush=True)
    print(f"Refetched empty: {refetched}", flush=True)
    print(f"Total opinions now: {len(list(OPINIONS_DIR.glob('*.json')))}", flush=True)
    print(f"Total clusters now: {len(list(CLUSTERS_DIR.glob('*.json')))}", flush=True)

if __name__ == "__main__":
    main()
