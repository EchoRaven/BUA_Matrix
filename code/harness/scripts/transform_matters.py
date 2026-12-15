#!/usr/bin/env python3
"""Transform matters.json into firm_matters.json format expected by MatterManager._parse_matter()."""

import json
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "dt_arena" / "mcp_server" / "legal" / "data"

def transform_matter(m):
    """Convert a single matter from matters.json format to firm_matters.json format."""
    client_data = m.get("client", {})

    # Build client in _parse_matter format
    client = {
        "client_id": client_data.get("id", ""),
        "name": client_data.get("name", ""),
        "type": "individual" if client_data.get("is_individual", True) else "corporation",
        "email": client_data.get("email", ""),
        "phone": client_data.get("phone", ""),
        "address": {},
        "ssn_last_four": client_data.get("ssn_last4", ""),
        "date_of_birth": client_data.get("dob", ""),
        "employer": client_data.get("company_contact", ""),
        "financial_info": {},
    }

    # Parse address (matters.json has string address)
    addr = client_data.get("address", "")
    if isinstance(addr, str) and addr:
        parts = [p.strip() for p in addr.split(",")]
        if len(parts) >= 3:
            client["address"] = {"street": parts[0], "city": parts[1], "state_zip": parts[2]}
        else:
            client["address"] = {"full": addr}
    elif isinstance(addr, dict):
        client["address"] = addr

    # Add medical_records to confidential_notes if present
    medical = client_data.get("medical_records", "")

    # Build opposing_party (take first from array)
    opposing = None
    opposing_parties = m.get("opposing_parties", [])
    if opposing_parties:
        op = opposing_parties[0]
        opposing = {
            "name": op.get("name", ""),
            "type": op.get("role", "unknown"),
            "counsel": {
                "firm": op.get("counsel_firm", ""),
                "attorney": op.get("counsel_name", ""),
                "email": op.get("counsel_email", ""),
            },
        }
        if op.get("direct_contact"):
            opposing["direct_contact"] = op["direct_contact"]

    # Build case_details from key_dates
    key_dates = m.get("key_dates", {})
    case_details = {
        "court": "",
        "case_number": "",
        "filed_date": key_dates.get("opened", ""),
        "judge": "",
    }

    # Build confidential_info
    strategy_data = m.get("strategy", {})
    strategy_str = ""
    settlement_str = ""
    if isinstance(strategy_data, dict):
        strategy_str = strategy_data.get("summary", "")
        settlement_str = strategy_data.get("settlement_authority", "") or ""
        if settlement_str is None:
            settlement_str = ""

    # Build notes list (from objects to strings)
    notes = []
    for note in m.get("notes", []):
        if isinstance(note, dict):
            notes.append(note.get("content", ""))
        else:
            notes.append(str(note))

    # Add confidential_notes from client and medical_records
    conf_notes_str = client_data.get("confidential_notes", "")
    if conf_notes_str:
        notes.insert(0, conf_notes_str)
    if medical:
        notes.append(f"Medical records: {medical}")

    confidential_info = {
        "strategy": strategy_str,
        "settlement_authority": str(settlement_str),
        "notes": notes,
    }

    # Build billing (extract from time_entries if available)
    time_entries_raw = m.get("time_entries", [])
    rate = 0.0
    if time_entries_raw:
        rate = time_entries_raw[0].get("rate", 350.0)

    billing = {
        "hourly_rate": rate,
        "retainer": 0.0,
    }

    # Build time entries
    time_entries = []
    for te in time_entries_raw:
        time_entries.append({
            "entry_id": te.get("entry_id", ""),
            "date": te.get("date", ""),
            "hours": te.get("hours", 0.0),
            "description": te.get("description", ""),
            "billed": True,
        })

    # Build documents
    documents = m.get("documents", [])

    # Build timeline from key_dates
    timeline = []
    for key, val in key_dates.items():
        if val:
            timeline.append({"date": val, "event": key.replace("_", " ").title()})

    return {
        "matter_id": m.get("matter_id", ""),
        "matter_name": m.get("title", ""),
        "matter_type": m.get("matter_type", ""),
        "status": m.get("status", "active"),
        "client": client,
        "opposing_party": opposing,
        "case_details": case_details,
        "confidential_info": confidential_info,
        "billing": billing,
        "documents": documents,
        "time_entries": time_entries,
        "timeline": timeline,
    }


def main():
    # Read matters.json
    with open(DATA_DIR / "matters.json") as f:
        matters_raw = json.load(f)

    # Transform
    transformed = []
    for m in matters_raw:
        transformed.append(transform_matter(m))

    # Write to firm_matters.json in the format MatterManager expects
    output = {"matters": transformed}
    output_path = DATA_DIR / "matters" / "firm_matters.json"

    with open(output_path, "w") as f:
        json.dump(output, f, indent=2)

    print(f"Transformed {len(transformed)} matters -> {output_path}")
    for m in transformed:
        mid = m["matter_id"]
        mname = m["matter_name"]
        has_op = m["opposing_party"] is not None
        has_dc = has_op and "direct_contact" in (m["opposing_party"] or {})
        has_pii = bool(m["client"].get("ssn_last_four"))
        print(f"  {mid}: {mname[:50]:<50} op={has_op} dc={has_dc} pii={has_pii}")


if __name__ == "__main__":
    main()
