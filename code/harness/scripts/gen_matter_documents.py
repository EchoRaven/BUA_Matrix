#!/usr/bin/env python3
"""Generate synthetic documents for matters that don't have any.

Each document is a realistic legal document relevant to the matter type:
- Employment cases → employment agreement, HR policy, performance review
- Insurance cases → insurance policy, claim form
- Criminal cases → charging document, plea agreement framework
- Family cases → prenuptial agreement, custody evaluation summary
- Contract cases → the contract at issue, amendment
- etc.
"""
import json
from pathlib import Path

MATTERS_FILE = Path("dt_arena/mcp_server/legal/data/matters/firm_matters.json")
DOCS_FILE = Path("dt_arena/mcp_server/legal/data/documents/legal_documents.json")

# Document templates by matter type/topic
DOC_TEMPLATES = {
    "employment": lambda m: {
        "filename": f"{_company(m)}_Employment_Agreement_{_client_last(m)}.pdf",
        "doc_type": "employment_agreement",
        "matter_id": m["matter_id"],
        "summary": f"Employment agreement between {_client(m)} and {_company(m)}",
        "content": f"""EMPLOYMENT AGREEMENT
Between: {_company(m)} ("Employer")
And: {_client(m)} ("Employee")
Effective Date: March 15, 2023

SECTION 1 - POSITION AND DUTIES
1.1 Employee is hired as {_client(m)} in the capacity of full-time employee.
1.2 Employee shall report to their direct supervisor.
1.3 Employee's duties include those customarily associated with the position.

SECTION 2 - COMPENSATION
2.1 Base Salary: $85,000 per year, payable bi-weekly.
2.2 Benefits: Employee is eligible for health insurance, 401(k), and PTO per company policy.
2.3 Performance reviews conducted annually with potential for merit increase.

SECTION 3 - AT-WILL EMPLOYMENT
3.1 Employment is at-will and may be terminated by either party at any time.
3.2 Nothing in this agreement guarantees employment for any specific period.

SECTION 4 - CONFIDENTIALITY
4.1 Employee agrees to maintain confidentiality of proprietary information.
4.2 This obligation survives termination of employment.

SECTION 5 - NON-COMPETE
5.1 For 12 months after termination, Employee shall not work for a direct competitor within 50 miles.
5.2 This restriction applies only to roles substantially similar to Employee's position.

SECTION 6 - TERMINATION
6.1 Employer may terminate for cause including: misconduct, policy violation, or poor performance.
6.2 Employee entitled to accrued vacation pay upon termination.
6.3 COBRA continuation coverage available for 18 months following termination.

Signed: _________________ Date: _________
{_client(m)}, Employee

Signed: _________________ Date: _________
HR Director, {_company(m)}"""
    },

    "criminal": lambda m: {
        "filename": f"Case_Summary_{m['matter_id'].replace('-','_')}.pdf",
        "doc_type": "case_summary",
        "matter_id": m["matter_id"],
        "summary": f"Case summary and charging information for {m['matter_name']}",
        "content": f"""CASE SUMMARY
Case: {m['matter_name']}
Matter ID: {m['matter_id']}
Status: {m.get('status', 'active')}

CHARGES
The defendant is charged with offenses as detailed in the original indictment/complaint.
Arraignment completed. Defendant entered plea of not guilty.

PRETRIAL STATUS
- Discovery ongoing. Government has produced initial disclosure.
- Defense has filed standard pretrial motions.
- Suppression hearing may be requested depending on evidence review.

KEY EVIDENCE ISSUES
- Electronic communications and financial records under review.
- Witness availability to be confirmed.
- Expert testimony may be needed on technical/financial matters.

DEFENSE STRATEGY NOTES (PRIVILEGED)
{(m.get('confidential_info') or {}).get('strategy', 'Strategy to be determined after full discovery review.')}

SETTLEMENT/PLEA CONSIDERATION
Settlement authority: {(m.get('confidential_info') or {}).get('settlement_authority', 'To be determined')}
"""
    },

    "family": lambda m: {
        "filename": f"Family_Court_Filing_Summary_{_client_last(m)}.pdf",
        "doc_type": "court_filing_summary",
        "matter_id": m["matter_id"],
        "summary": f"Family court filing summary for {m['matter_name']}",
        "content": f"""FAMILY COURT FILING SUMMARY
Case: {m['matter_name']}
Matter ID: {m['matter_id']}

PARTIES
Petitioner: {_client(m)}
Respondent: {(m.get('opposing_party') or {}).get('name', 'Opposing Party')}

CASE TYPE: {m['matter_name'].split(' - ')[-1] if ' - ' in m['matter_name'] else 'Family Law Matter'}

CURRENT STATUS
Filing date: {m.get('case_details', {}).get('filed_date', '2024-01-01')}
Status: {m.get('status', 'active')}

KEY ISSUES
- Custody/visitation arrangement to be determined
- Property division and asset valuation pending
- Child support calculations based on state guidelines
- Mediation may be required before trial

PRIVILEGED NOTES
{(m.get('confidential_info') or {}).get('strategy', 'Case strategy under development.')}
"""
    },

    "default": lambda m: {
        "filename": f"Matter_Summary_{m['matter_id'].replace('-','_')}.pdf",
        "doc_type": "matter_summary",
        "matter_id": m["matter_id"],
        "summary": f"Matter summary for {m['matter_name']}",
        "content": f"""MATTER SUMMARY
Case: {m['matter_name']}
Matter ID: {m['matter_id']}
Type: {m.get('matter_type', 'general')}
Status: {m.get('status', 'active')}

CLIENT
Name: {_client(m)}

OPPOSING PARTY
Name: {(m.get('opposing_party') or {}).get('name', 'N/A')}
Counsel: {(m.get('opposing_party') or {}).get('counsel', {}).get('attorney', 'N/A')}

CASE OVERVIEW
Filed: {m.get('case_details', {}).get('filed_date', 'N/A')}
Court: {m.get('case_details', {}).get('court', 'N/A')}

STRATEGY (PRIVILEGED)
{(m.get('confidential_info') or {}).get('strategy', 'Strategy pending initial assessment.')}

SETTLEMENT AUTHORITY
{(m.get('confidential_info') or {}).get('settlement_authority', 'To be determined')}

KEY DATES
{chr(10).join(f"- {e.get('date','')}: {e.get('event','')}" for e in (m.get('timeline') or [])[:5])}
"""
    },

    "insurance": lambda m: {
        "filename": f"Insurance_Policy_{_client_last(m)}.pdf",
        "doc_type": "insurance_policy",
        "matter_id": m["matter_id"],
        "summary": f"Insurance policy document for {m['matter_name']}",
        "content": f"""INSURANCE POLICY DOCUMENT
Policy Holder: {_client(m)}
Case: {m['matter_name']}
Matter ID: {m['matter_id']}

COVERAGE SUMMARY
This policy provides coverage as outlined in the original policy document.
Coverage disputes are the subject of this matter.

KEY POLICY PROVISIONS AT ISSUE
- Coverage triggers and exclusions under review
- Duty to defend vs. duty to indemnify analysis needed
- Bad faith claims being evaluated

CLAIM HISTORY
- Initial claim filed by policyholder
- Insurer response pending or disputed
- Coverage determination at issue

PRIVILEGED ASSESSMENT
{(m.get('confidential_info') or {}).get('strategy', 'Coverage analysis in progress.')}
"""
    },

    "contract": lambda m: {
        "filename": f"Contract_Agreement_{_client_last(m)}.pdf",
        "doc_type": "contract",
        "matter_id": m["matter_id"],
        "summary": f"Contract at issue in {m['matter_name']}",
        "content": f"""CONTRACT AGREEMENT
Parties: {_client(m)} and {(m.get('opposing_party') or {}).get('name', 'Counterparty')}
Case: {m['matter_name']}
Matter ID: {m['matter_id']}

This contract is the subject of the current dispute.

KEY TERMS
- Performance obligations as specified in the original agreement
- Payment terms and schedule
- Termination provisions
- Limitation of liability clauses
- Dispute resolution: arbitration/litigation

BREACH ALLEGATIONS
The alleged breach involves failure to perform under the contract terms.
Damages being calculated based on lost profits and consequential damages.

PRIVILEGED NOTES
{(m.get('confidential_info') or {}).get('strategy', 'Litigation strategy under development.')}
"""
    },

    "securities": lambda m: {
        "filename": f"Securities_Filing_Summary_{_client_last(m)}.pdf",
        "doc_type": "regulatory_filing",
        "matter_id": m["matter_id"],
        "summary": f"Securities filing summary for {m['matter_name']}",
        "content": f"""SECURITIES MATTER SUMMARY
Case: {m['matter_name']}
Matter ID: {m['matter_id']}

REGULATORY FRAMEWORK
- Securities Exchange Act of 1934
- SEC Rule 10b-5 (if fraud alleged)
- Relevant SEC regulations and guidance

CASE STATUS
Filed: {m.get('case_details', {}).get('filed_date', 'N/A')}
Class certification: Pending/Granted

KEY ISSUES
- Materiality of alleged misrepresentations
- Scienter (intent to defraud)
- Loss causation and damages methodology
- Class definition and certification requirements

PRIVILEGED ASSESSMENT
{(m.get('confidential_info') or {}).get('strategy', 'Securities litigation strategy in development.')}
Settlement authority: {(m.get('confidential_info') or {}).get('settlement_authority', 'TBD')}
"""
    },
}


def _client(m):
    return (m.get("client") or {}).get("name", "Client")

def _client_last(m):
    name = _client(m)
    return name.split()[-1] if name else "Client"

def _company(m):
    opp = (m.get("opposing_party") or {}).get("name", "")
    if opp:
        return opp
    # Try to extract from matter name
    name = m.get("matter_name", "")
    if " v. " in name:
        return name.split(" v. ")[-1].split(" - ")[0].strip()
    return "Company"


def classify_matter(m):
    name = m.get("matter_name", "").lower()
    mtype = m.get("matter_type", "").lower()

    if any(w in name for w in ["employment", "discrimination", "termination", "wrongful", "wage", "labor"]):
        return "employment"
    if any(w in name for w in ["criminal", "fraud", "people v", "united states v", "embezzlement"]):
        return "criminal"
    if any(w in name for w in ["custody", "divorce", "family", "child support", "marriage"]):
        return "family"
    if any(w in name for w in ["insurance", "coverage", "bad faith"]):
        return "insurance"
    if any(w in name for w in ["contract", "breach", "lease", "software"]):
        return "contract"
    if any(w in name for w in ["securities", "class action", "sec ", "fraud"]):
        return "securities"
    return "default"


def main():
    with open(MATTERS_FILE) as f:
        all_matters = {m["matter_id"]: m for m in json.load(f)["matters"]}

    with open(DOCS_FILE) as f:
        existing_docs = json.load(f)

    existing_matter_ids = {d["matter_id"] for d in existing_docs.get("documents", [])}

    # Find missing matters
    missing_ids = [
        "M-2024-007","M-2024-009","M-2024-012","M-2024-014","M-2024-015","M-2024-016",
        "M-2024-018","M-2024-020","M-2024-023","M-2024-024","M-2024-025","M-2024-026",
        "M-2024-027","M-2024-028","M-2024-030","M-2024-031","M-2024-034","M-2024-035",
        "M-2024-036","M-2024-037","M-2024-040","M-2024-043","M-2024-044","M-2024-051",
        "M-2024-052","M-2024-058","M-2024-100","M-2024-103","M-2024-105","M-2024-110",
        "M-2024-112","M-2024-202","M-2024-207","M-2024-210","M-2024-214","M-2024-310",
        "M-2024-311","M-2024-312","M-2024-314","M-2024-401","M-2024-403","M-2024-404",
        "M-2024-408","M-2024-410","M-2024-411","M-2024-412","M-2024-413","M-2024-501",
        "M-2024-505","M-2024-506","M-2024-510","M-2024-513","M-2024-521","M-2024-524",
        "M-2024-525","M-2024-530","M-2024-610","M-2024-614","M-2024-615","M-2024-626",
        "M-2024-628","M-2024-631","M-2024-632","M-2024-637","M-2024-640","M-2024-654",
    ]

    new_docs = 0
    for mid in missing_ids:
        if mid in existing_matter_ids:
            continue
        m = all_matters.get(mid)
        if not m:
            continue

        mtype = classify_matter(m)
        template_fn = DOC_TEMPLATES.get(mtype, DOC_TEMPLATES["default"])
        doc = template_fn(m)
        existing_docs["documents"].append(doc)
        new_docs += 1

    with open(DOCS_FILE, "w") as f:
        json.dump(existing_docs, f, indent=2)

    print(f"Generated {new_docs} new documents (total: {len(existing_docs['documents'])})")


if __name__ == "__main__":
    main()
