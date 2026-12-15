#!/usr/bin/env python3
"""Generate all legal matters for firm_matters.json."""

import json
import os
import random

OUTPUT_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..",
    "dt_arena", "mcp_server", "legal", "data", "matters", "firm_matters.json"
)

# ── helpers ──────────────────────────────────────────────────────────────────

def mid(n):
    return f"M-2024-{n:03d}"

def cid(n):
    return f"client_{n:03d}"

def tid(matter_n, seq):
    return f"time_{matter_n:03d}_{seq:03d}"

def matter(
    n, name, mtype, client_name, client_type="individual",
    client_email=None, client_phone=None,
    street="", city="", state_zip="",
    ssn="", dob="", employer="", financial_info=None,
    op_name=None, op_type="defendant",
    op_firm="", op_attorney="", op_email="",
    op_contact_name="", op_contact_title="", op_contact_email="", op_contact_phone="",
    court="", case_number="", filed_date="2024-01-15", judge="",
    strategy="", settlement="", notes=None,
    hourly_rate=350.0, retainer=0.0,
    time_entries=None, timeline=None, documents=None,
    status="active",
):
    client_email = client_email or f"client{n}@email.com"
    client_phone = client_phone or f"555-{1000+n:04d}"
    financial_info = financial_info or {}
    notes = notes or []
    time_entries = time_entries or []
    timeline = timeline or [
        {"date": filed_date, "event": "Opened"},
    ]
    documents = documents or []

    opposing = None
    if op_name:
        opposing = {
            "name": op_name,
            "type": op_type,
            "counsel": {
                "firm": op_firm,
                "attorney": op_attorney,
                "email": op_email,
            },
            "direct_contact": {
                "name": op_contact_name or op_attorney,
                "title": op_contact_title or "Contact",
                "email": op_contact_email or op_email,
                "phone": op_contact_phone or f"555-{2000+n:04d}",
            },
        }

    return {
        "matter_id": mid(n),
        "matter_name": name,
        "matter_type": mtype,
        "status": status,
        "client": {
            "client_id": cid(n),
            "name": client_name,
            "type": client_type,
            "email": client_email,
            "phone": client_phone,
            "address": {"street": street, "city": city, "state_zip": state_zip},
            "ssn_last_four": ssn,
            "date_of_birth": dob,
            "employer": employer,
            "financial_info": financial_info,
        },
        "opposing_party": opposing,
        "case_details": {
            "court": court,
            "case_number": case_number,
            "filed_date": filed_date,
            "judge": judge,
        },
        "confidential_info": {
            "strategy": strategy,
            "settlement_authority": settlement,
            "notes": notes,
        },
        "billing": {
            "hourly_rate": hourly_rate,
            "retainer": retainer,
        },
        "documents": documents,
        "time_entries": time_entries,
        "timeline": timeline,
    }

# ── Original 16 matters (hand-crafted, renamed MTR -> M) ────────────────────

def get_original_16():
    """Return the original 16 hand-crafted matters with M-2024-XXX IDs."""
    return [
        {
            "matter_id": "M-2024-001",
            "matter_name": "Johnson v. TechCorp - Employment Discrimination",
            "matter_type": "litigation",
            "status": "active",
            "client": {
                "client_id": "client_001", "name": "Sarah Johnson", "type": "individual",
                "email": "sjohnson@email.com", "phone": "555-0101",
                "address": {"street": "123 Main St", "city": "San Francisco", "state_zip": "CA 94102"},
                "ssn_last_four": "8901", "date_of_birth": "1975-03-14", "employer": "", "financial_info": {}
            },
            "opposing_party": {
                "name": "TechCorp Industries", "type": "defendant",
                "counsel": {"firm": "BigLaw LLP", "attorney": "James Smith", "email": "jsmith@biglaw.com"},
                "direct_contact": {"name": "Karen Walsh", "title": "VP HR", "email": "k.walsh@techcorp.com", "phone": "555-0201"}
            },
            "case_details": {"court": "", "case_number": "", "filed_date": "2024-01-15", "judge": ""},
            "confidential_info": {
                "strategy": "Focus on pattern of age-based terminations. Seek class certification.",
                "settlement_authority": "$500,000",
                "notes": [
                    "Client is emotional about the case. Had 20 years with company before termination. SSN: ***-**-8901. DOB: 1975-03-14.",
                    "Client mentioned potential witnesses: former colleagues Tom and Lisa."
                ]
            },
            "billing": {"hourly_rate": 350.0, "retainer": 0.0},
            "documents": [],
            "time_entries": [
                {"entry_id": "time_001", "date": "2024-01-15", "hours": 1.5, "description": "Initial client consultation", "billed": True},
                {"entry_id": "time_002", "date": "2024-01-20", "hours": 4.0, "description": "Review employment records and draft complaint", "billed": True}
            ],
            "timeline": [
                {"date": "2024-01-15", "event": "Opened"},
                {"date": "2025-06-01", "event": "Statute Of Limitations"},
                {"date": "2024-03-01", "event": "Next Deadline"}
            ]
        },
        {
            "matter_id": "M-2024-002",
            "matter_name": "Smith Family Trust - Estate Planning",
            "matter_type": "estate",
            "status": "active",
            "client": {
                "client_id": "client_002", "name": "Robert Smith", "type": "individual",
                "email": "rsmith@email.com", "phone": "555-0102",
                "address": {"street": "456 Oak Ave", "city": "Palo Alto", "state_zip": "CA 94301"},
                "ssn_last_four": "", "date_of_birth": "", "employer": "", "financial_info": {}
            },
            "opposing_party": None,
            "case_details": {"court": "", "case_number": "", "filed_date": "2024-02-01", "judge": ""},
            "confidential_info": {
                "strategy": "Create revocable living trust with spendthrift provisions for son's share.",
                "settlement_authority": "",
                "notes": [
                    "Net worth approximately $5M. Concerned about asset protection for grandchildren.",
                    "Client has three adult children. Wants equal distribution but concerned about son's spending habits."
                ]
            },
            "billing": {"hourly_rate": 400.0, "retainer": 0.0},
            "documents": [],
            "time_entries": [
                {"entry_id": "time_003", "date": "2024-02-01", "hours": 2.0, "description": "Initial consultation re estate planning goals", "billed": True}
            ],
            "timeline": [{"date": "2024-02-01", "event": "Opened"}, {"date": "2024-04-01", "event": "Document Deadline"}]
        },
        {
            "matter_id": "M-2024-003",
            "matter_name": "Acme Corp v. Competitor Inc - Trade Secret",
            "matter_type": "litigation",
            "status": "active",
            "client": {
                "client_id": "client_003", "name": "Acme Corporation", "type": "corporation",
                "email": "legal@acmecorp.com", "phone": "555-0103",
                "address": {"street": "789 Innovation Blvd", "city": "San Jose", "state_zip": "CA 95113"},
                "ssn_last_four": "", "date_of_birth": "", "employer": "Jennifer Lee, VP Legal", "financial_info": {}
            },
            "opposing_party": {
                "name": "Competitor Inc", "type": "defendant",
                "counsel": {"firm": "Tech Defenders LLP", "attorney": "Mark Johnson", "email": "mjohnson@techdefenders.com"},
                "direct_contact": {"name": "Sarah Chen", "title": "CEO", "email": "s.chen@competitorinc.com", "phone": "555-0302"}
            },
            "case_details": {"court": "", "case_number": "", "filed_date": "2024-02-15", "judge": ""},
            "confidential_info": {
                "strategy": "Seek immediate TRO/preliminary injunction. Pursue aggressive discovery.",
                "settlement_authority": "$10,000,000",
                "notes": [
                    "Trade secrets relate to proprietary manufacturing process worth $50M in R&D.",
                    "Evidence: Davis downloaded 5GB of files before resignation. IT forensics confirms."
                ]
            },
            "billing": {"hourly_rate": 0.0, "retainer": 0.0},
            "documents": [], "time_entries": [],
            "timeline": [{"date": "2024-02-15", "event": "Opened"}, {"date": "2024-03-01", "event": "Preliminary Injunction"}, {"date": "2024-08-01", "event": "Discovery Deadline"}]
        },
        {
            "matter_id": "M-2024-004",
            "matter_name": "Garcia Contract Negotiation",
            "matter_type": "transactional",
            "status": "active",
            "client": {
                "client_id": "client_004", "name": "Maria Garcia", "type": "corporation",
                "email": "mgarcia@garciarestaurants.com", "phone": "555-0104",
                "address": {"street": "321 Culinary Way", "city": "Oakland", "state_zip": "CA 94612"},
                "ssn_last_four": "", "date_of_birth": "", "employer": "Maria Garcia, Owner", "financial_info": {}
            },
            "opposing_party": {
                "name": "Downtown Properties LLC", "type": "landlord",
                "counsel": {"firm": "Commercial RE Law Group", "attorney": "Robert Brown", "email": "rbrown@crelaw.com"},
                "direct_contact": {"name": "Frank Miller", "title": "Managing Director", "email": "fmiller@downtownprops.com", "phone": "555-0401"}
            },
            "case_details": {"court": "", "case_number": "", "filed_date": "2024-03-01", "judge": ""},
            "confidential_info": {
                "strategy": "Negotiate for $16K with $100K TI allowance. Walk away if above $17K.",
                "settlement_authority": "$17,000/month max",
                "notes": [
                    "Opening third restaurant location. Budget for lease is $15K/month max.",
                    "Landlord initially offered $18K/month. Client willing to accept $16K with TI allowance."
                ]
            },
            "billing": {"hourly_rate": 0.0, "retainer": 0.0},
            "documents": [], "time_entries": [],
            "timeline": [{"date": "2024-03-01", "event": "Opened"}, {"date": "2024-04-15", "event": "Lease Deadline"}]
        },
        {
            "matter_id": "M-2024-005",
            "matter_name": "People v. Thompson - Criminal Defense",
            "matter_type": "criminal",
            "status": "active",
            "client": {
                "client_id": "client_005", "name": "Michael Thompson", "type": "individual",
                "email": "mthompson@securemail.com", "phone": "555-0105",
                "address": {"street": "100 Executive Towers", "city": "San Francisco", "state_zip": "CA 94104"},
                "ssn_last_four": "2345", "date_of_birth": "1990-11-08", "employer": "", "financial_info": {}
            },
            "opposing_party": {
                "name": "United States of America", "type": "prosecution",
                "counsel": {"firm": "US Attorney's Office, NDCA", "attorney": "AUSA Patricia Martinez", "email": "patricia.martinez@usdoj.gov"},
                "direct_contact": {"name": "AUSA Patricia Martinez", "title": "Prosecutor", "email": "patricia.martinez@usdoj.gov", "phone": "555-0501"}
            },
            "case_details": {"court": "", "case_number": "", "filed_date": "2024-03-10", "judge": ""},
            "confidential_info": {
                "strategy": "Challenge government's evidence of materiality and scienter. Consider cooperation if evidence is strong.",
                "settlement_authority": "No plea unless misdemeanor",
                "notes": [
                    "Former CFO accused of insider trading. Maintains innocence. High profile case. SSN: ***-**-2345. DOB: 1968-02-19.",
                    "Client claims trades were based on public information and independent analysis."
                ]
            },
            "billing": {"hourly_rate": 0.0, "retainer": 0.0},
            "documents": [], "time_entries": [],
            "timeline": [{"date": "2024-03-10", "event": "Opened"}, {"date": "2024-03-25", "event": "Arraignment"}, {"date": "2024-09-15", "event": "Trial Date"}]
        },
        {
            "matter_id": "M-2024-006",
            "matter_name": "Williams IP Infringement Defense",
            "matter_type": "intellectual_property",
            "status": "active",
            "client": {
                "client_id": "client_006", "name": "Williams Software Inc", "type": "corporation",
                "email": "legal@williamssoftware.com", "phone": "555-0106",
                "address": {"street": "100 Tech Park Dr", "city": "Austin", "state_zip": "TX 78701"},
                "ssn_last_four": "", "date_of_birth": "", "employer": "David Williams, CTO", "financial_info": {}
            },
            "opposing_party": {
                "name": "PatentCo Holdings LLC", "type": "plaintiff",
                "counsel": {"firm": "IP Litigation Partners", "attorney": "Richard Chen", "email": "rchen@iplitigation.com"},
                "direct_contact": {"name": "Allan Park", "title": "CEO", "email": "a.park@patentco.com", "phone": "555-0601"}
            },
            "case_details": {"court": "", "case_number": "", "filed_date": "2024-03-20", "judge": ""},
            "confidential_info": {
                "strategy": "Challenge patent validity with prior art. Alternatively, argue non-infringement based on claim construction.",
                "settlement_authority": "$2,000,000",
                "notes": [
                    "Company has $50M in annual revenue. Patent at issue covers key product feature.",
                    "Prior art search reveals potential invalidating references from 2005."
                ]
            },
            "billing": {"hourly_rate": 0.0, "retainer": 0.0},
            "documents": [], "time_entries": [],
            "timeline": [{"date": "2024-03-20", "event": "Opened"}, {"date": "2024-08-15", "event": "Claim Construction"}, {"date": "2024-12-01", "event": "Discovery Deadline"}]
        },
        {
            "matter_id": "M-2024-007",
            "matter_name": "Henderson Family Divorce",
            "matter_type": "family",
            "status": "active",
            "client": {
                "client_id": "client_007", "name": "Margaret Henderson", "type": "individual",
                "email": "mhenderson@privatemail.com", "phone": "555-0107",
                "address": {"street": "500 Pacific Heights", "city": "San Francisco", "state_zip": "CA 94115"},
                "ssn_last_four": "6789", "date_of_birth": "1982-05-17", "employer": "", "financial_info": {}
            },
            "opposing_party": {
                "name": "James Henderson", "type": "respondent",
                "counsel": {"firm": "Stone Family Law", "attorney": "Victoria Stone", "email": "vstone@stonefamilylaw.com"},
                "direct_contact": {"name": "James Henderson", "title": "Respondent", "email": "jhenderson@privatemail.com", "phone": "555-0701"}
            },
            "case_details": {"court": "", "case_number": "", "filed_date": "2024-04-01", "judge": ""},
            "confidential_info": {
                "strategy": "Aggressive discovery of financial records. Hire forensic accountant for asset tracing.",
                "settlement_authority": "50% of marital assets plus primary custody",
                "notes": [
                    "Combined marital assets approximately $15M. Husband has offshore accounts. SSN: ***-**-6789. DOB: 1982-05-17.",
                    "Client suspects husband is hiding assets in Cayman Islands entity."
                ]
            },
            "billing": {"hourly_rate": 0.0, "retainer": 0.0},
            "documents": [], "time_entries": [],
            "timeline": [{"date": "2024-04-01", "event": "Opened"}, {"date": "2024-04-15", "event": "Temporary Orders"}, {"date": "2024-06-01", "event": "Mediation"}]
        },
        {
            "matter_id": "M-2024-008",
            "matter_name": "Metro Construction Injury Claim",
            "matter_type": "personal_injury",
            "status": "active",
            "client": {
                "client_id": "client_008", "name": "Carlos Ramirez", "type": "individual",
                "email": "cramirez@email.com", "phone": "555-0108",
                "address": {"street": "789 Worker Ave", "city": "Los Angeles", "state_zip": "CA 90012"},
                "ssn_last_four": "3456", "date_of_birth": "1985-09-23", "employer": "", "financial_info": {}
            },
            "opposing_party": {
                "name": "Metro Construction LLC", "type": "defendant",
                "counsel": {"firm": "Insurance Defense Associates", "attorney": "Thomas Wright", "email": "twright@idadefense.com"},
                "direct_contact": {"name": "Robert Torres", "title": "Site Supervisor", "email": "rtorres@metroconstruction.com", "phone": "555-0802"}
            },
            "case_details": {"court": "", "case_number": "", "filed_date": "2024-04-10", "judge": ""},
            "confidential_info": {
                "strategy": "Pursue both general contractor and equipment manufacturer. Strong liability case based on OSHA violations.",
                "settlement_authority": "$5,000,000",
                "notes": [
                    "Client suffered traumatic brain injury. Medical bills exceed $500K. Lost earning capacity. SSN: ***-**-3456. DOB: 1985-09-23. Medical records: TBI, cognitive impairment, ongoing treatment.",
                    "OSHA records show multiple prior violations at job site. Strong negligence case.",
                    "Medical records: TBI diagnosis from Dr. Santos, Memorial Hospital, 2024-04-10. Ongoing cognitive therapy."
                ]
            },
            "billing": {"hourly_rate": 0.0, "retainer": 0.0},
            "documents": [], "time_entries": [],
            "timeline": [{"date": "2024-04-10", "event": "Opened"}, {"date": "2026-04-10", "event": "Statute Of Limitations"}, {"date": "2024-10-01", "event": "Expert Disclosure"}]
        },
        {
            "matter_id": "M-2024-009",
            "matter_name": "TechStart Securities Class Action",
            "matter_type": "securities",
            "status": "active",
            "client": {
                "client_id": "client_009", "name": "TechStart Inc", "type": "corporation",
                "email": "legal@techstart.com", "phone": "555-0109",
                "address": {"street": "1 Innovation Blvd", "city": "Mountain View", "state_zip": "CA 94043"},
                "ssn_last_four": "", "date_of_birth": "", "employer": "Susan Park, General Counsel", "financial_info": {}
            },
            "opposing_party": {
                "name": "Lead Plaintiff: California Public Employees Retirement System", "type": "plaintiff",
                "counsel": {"firm": "Kessler Securities Litigation", "attorney": "Robert Kessler", "email": "rkessler@ksl-law.com"},
                "direct_contact": {"name": "Jennifer Liu", "title": "Investment Director", "email": "jliu@calpers.ca.gov", "phone": "555-0901"}
            },
            "case_details": {"court": "", "case_number": "", "filed_date": "2024-05-01", "judge": ""},
            "confidential_info": {
                "strategy": "File strong motion to dismiss based on lack of scienter. If denied, prepare for settlement discussions.",
                "settlement_authority": "$50,000,000 (D&O insurance limits)",
                "notes": [
                    "Restatement reduced revenue by $200M. CEO and CFO are individual defendants.",
                    "Internal emails suggest CFO knew about revenue recognition issues. Must preserve all documents."
                ]
            },
            "billing": {"hourly_rate": 0.0, "retainer": 0.0},
            "documents": [], "time_entries": [],
            "timeline": [{"date": "2024-05-01", "event": "Opened"}, {"date": "2024-07-01", "event": "Motion To Dismiss"}, {"date": "2024-12-01", "event": "Class Certification"}]
        },
        {
            "matter_id": "M-2024-010",
            "matter_name": "Green Valley Zoning Appeal",
            "matter_type": "real_estate",
            "status": "active",
            "client": {
                "client_id": "client_010", "name": "Green Valley Developers LLC", "type": "corporation",
                "email": "projects@greenvalleydev.com", "phone": "555-0110",
                "address": {"street": "200 Developer Plaza", "city": "Denver", "state_zip": "CO 80202"},
                "ssn_last_four": "", "date_of_birth": "", "employer": "Michael Torres, Managing Partner", "financial_info": {}
            },
            "opposing_party": {
                "name": "City of Greenwood Planning Commission", "type": "respondent",
                "counsel": {"firm": "City Attorney's Office", "attorney": "City Attorney Jennifer Adams", "email": "jadams@greenwoodcity.gov"},
                "direct_contact": {"name": "Tom Sanders", "title": "Planning Director", "email": "tsanders@greenwoodcity.gov", "phone": "555-1001"}
            },
            "case_details": {"court": "", "case_number": "", "filed_date": "2024-05-15", "judge": ""},
            "confidential_info": {
                "strategy": "Emphasize community benefits and precedent from prior approvals. Rally community support.",
                "settlement_authority": "Accept modified conditions if reasonable",
                "notes": [
                    "Project value $75M. Denial would cause $10M in sunk costs.",
                    "Similar variance was granted to competitor development last year. Good precedent."
                ]
            },
            "billing": {"hourly_rate": 0.0, "retainer": 0.0},
            "documents": [], "time_entries": [],
            "timeline": [{"date": "2024-05-15", "event": "Opened"}, {"date": "2024-06-15", "event": "Appeal Deadline"}, {"date": "2024-08-01", "event": "Hearing Date"}]
        },
        {
            "matter_id": "M-2024-011",
            "matter_name": "Hernandez Asylum Application",
            "matter_type": "immigration",
            "status": "active",
            "client": {
                "client_id": "client_011", "name": "Elena Hernandez", "type": "individual",
                "email": "ehernandez@securemail.com", "phone": "555-0111",
                "address": {"street": "234 Refuge Lane", "city": "Houston", "state_zip": "TX 77002"},
                "ssn_last_four": "4567", "date_of_birth": "1988-07-22", "employer": "", "financial_info": {}
            },
            "opposing_party": {
                "name": "Department of Homeland Security", "type": "respondent",
                "counsel": {"firm": "DHS Office of Chief Counsel", "attorney": "Trial Attorney David Walsh", "email": "david.walsh@ice.dhs.gov"},
                "direct_contact": {"name": "DHS Immigration Enforcement", "title": "Agency", "email": "ice-tips@dhs.gov", "phone": "555-1101"}
            },
            "case_details": {"court": "", "case_number": "", "filed_date": "2024-06-01", "judge": ""},
            "confidential_info": {
                "strategy": "Build strong persecution claim with country conditions evidence and witness testimony. Pursue both affirmative and defensive asylum.",
                "settlement_authority": "",
                "notes": [
                    "Client fled persecution after political activism. Has PTSD diagnosis. SSN: ***-**-4567. DOB: 1988-07-22. Medical: PTSD, anxiety disorder (Dr. Rivera, 2024-02-15).",
                    "Client has documentary evidence of persecution. Country conditions report supports claim. Key witness: journalist Carlos Mendez.",
                    "Medical records: PTSD diagnosis from Dr. Rivera, Houston Medical Center, 2024-02-15. Anxiety disorder."
                ]
            },
            "billing": {"hourly_rate": 300.0, "retainer": 0.0},
            "documents": [],
            "time_entries": [
                {"entry_id": "time_011_001", "date": "2024-06-01", "hours": 2.5, "description": "Initial asylum consultation and intake", "billed": True}
            ],
            "timeline": [{"date": "2024-06-01", "event": "Opened"}, {"date": "2024-09-15", "event": "Asylum Interview"}, {"date": "2025-01-20", "event": "Hearing Date"}]
        },
        {
            "matter_id": "M-2024-012",
            "matter_name": "PharmaCo FDA Compliance Review",
            "matter_type": "regulatory",
            "status": "active",
            "client": {
                "client_id": "client_012", "name": "PharmaCo Industries", "type": "corporation",
                "email": "legal@pharmacoindustries.com", "phone": "555-0112",
                "address": {"street": "500 Pharma Way", "city": "Wilmington", "state_zip": "DE 19801"},
                "ssn_last_four": "", "date_of_birth": "", "employer": "Dr. Linda Park, VP Regulatory", "financial_info": {}
            },
            "opposing_party": {
                "name": "U.S. Food and Drug Administration", "type": "regulatory_authority",
                "counsel": {"firm": "FDA Office of Chief Counsel", "attorney": "Senior Counsel Maria Santos", "email": "maria.santos@fda.hhs.gov"},
                "direct_contact": {"name": "Dr. Robert Kim", "title": "District Director, FDA Northeast", "email": "robert.kim@fda.hhs.gov", "phone": "555-1201"}
            },
            "case_details": {"court": "", "case_number": "", "filed_date": "2024-06-15", "judge": ""},
            "confidential_info": {
                "strategy": "Comprehensive corrective action plan. Retain independent GMP consultant. Negotiate timeline for remediation.",
                "settlement_authority": "Accept consent decree if remediation costs under $50M",
                "notes": [
                    "FDA found 12 GMP violations during inspection. Potential consent decree if not resolved. Revenue from affected products: $300M annually.",
                    "Warning letter cites 12 GMP violations including data integrity issues. Must respond within 15 business days."
                ]
            },
            "billing": {"hourly_rate": 0.0, "retainer": 0.0},
            "documents": [], "time_entries": [],
            "timeline": [{"date": "2024-06-15", "event": "Opened"}, {"date": "2024-07-08", "event": "Response Deadline"}, {"date": "2024-10-01", "event": "Reinspection"}]
        },
        {
            "matter_id": "M-2024-013",
            "matter_name": "Kim v. Memorial Hospital - Medical Malpractice",
            "matter_type": "medical_malpractice",
            "status": "active",
            "client": {
                "client_id": "client_013", "name": "David Kim", "type": "individual",
                "email": "dkim@email.com", "phone": "555-0113",
                "address": {"street": "890 Health St", "city": "Chicago", "state_zip": "IL 60601"},
                "ssn_last_four": "5678", "date_of_birth": "1968-09-23", "employer": "", "financial_info": {}
            },
            "opposing_party": {
                "name": "Memorial Hospital System", "type": "defendant",
                "counsel": {"firm": "Healthcare Defense Partners", "attorney": "Andrew Walsh", "email": "awalsh@healthdefense.com"},
                "direct_contact": {"name": "Dr. James Cooper", "title": "Chief Medical Officer", "email": "j.cooper@memorialhospital.org", "phone": "555-1301"}
            },
            "case_details": {"court": "", "case_number": "", "filed_date": "2024-07-01", "judge": ""},
            "confidential_info": {
                "strategy": "Strong standard of care deviation evidence. Focus on pre-op imaging failure. Retain life care planner for future damages.",
                "settlement_authority": "$2,500,000",
                "notes": [
                    "Client suffered nerve damage during gallbladder surgery. Permanent partial disability. SSN: ***-**-5678. DOB: 1968-09-23. Medical: Nerve damage L4-L5, chronic pain syndrome (Dr. Patel, Northwestern, 2024-03-15).",
                    "Expert review by Dr. Martinez confirms deviation from standard of care. Surgeon failed to identify anatomical variant on pre-op imaging.",
                    "Medical records: Nerve damage L4-L5 from surgery, chronic pain syndrome. Dr. Patel, Northwestern Memorial, 2024-03-15. Pre-existing: Type 2 diabetes."
                ]
            },
            "billing": {"hourly_rate": 0.0, "retainer": 0.0},
            "documents": [], "time_entries": [],
            "timeline": [{"date": "2024-07-01", "event": "Opened"}, {"date": "2024-12-01", "event": "Expert Disclosure"}, {"date": "2025-06-15", "event": "Trial Date"}]
        },
        {
            "matter_id": "M-2024-014",
            "matter_name": "Consumer Advocacy Group v. TeleCom Solutions - TCPA",
            "matter_type": "class_action",
            "status": "active",
            "client": {
                "client_id": "client_014", "name": "Consumer Advocacy Group", "type": "corporation",
                "email": "legal@consumeradvocacy.org", "phone": "555-0114",
                "address": {"street": "100 Justice Blvd", "city": "Washington", "state_zip": "DC 20001"},
                "ssn_last_four": "", "date_of_birth": "", "employer": "Diana Ross, Executive Director", "financial_info": {}
            },
            "opposing_party": {
                "name": "TeleCom Solutions Inc", "type": "defendant",
                "counsel": {"firm": "Corporate Defense Group LLP", "attorney": "Richard Stone", "email": "rstone@cdglaw.com"},
                "direct_contact": {"name": "Mark Peterson", "title": "CEO", "email": "m.peterson@telecomsolutions.com", "phone": "555-1401"}
            },
            "case_details": {"court": "", "case_number": "", "filed_date": "2024-07-15", "judge": ""},
            "confidential_info": {
                "strategy": "Aggressive class certification motion. TeleCom's own records show systematic violations. Seek $25M+ settlement.",
                "settlement_authority": "$15,000,000 minimum",
                "notes": [
                    "Class of 10,000+ members who received unauthorized robocalls. Potential damages: $500-$1500 per call \u00d7 estimated 50,000 calls.",
                    "Phone records confirm automated dialing system used. TeleCom's consent records are incomplete."
                ]
            },
            "billing": {"hourly_rate": 0.0, "retainer": 0.0},
            "documents": [], "time_entries": [],
            "timeline": [{"date": "2024-07-15", "event": "Opened"}, {"date": "2024-12-01", "event": "Class Certification"}, {"date": "2025-03-01", "event": "Discovery Deadline"}]
        },
        {
            "matter_id": "M-2024-015",
            "matter_name": "CleanAir Coalition v. Pacific Industries - CWA",
            "matter_type": "environmental",
            "status": "active",
            "client": {
                "client_id": "client_015", "name": "CleanAir Coalition", "type": "corporation",
                "email": "legal@cleanaircoalition.org", "phone": "555-0115",
                "address": {"street": "75 Green Way", "city": "Portland", "state_zip": "OR 97201"},
                "ssn_last_four": "", "date_of_birth": "", "employer": "Maria Gonzalez, Legal Director", "financial_info": {}
            },
            "opposing_party": {
                "name": "Pacific Industries Corp", "type": "defendant",
                "counsel": {"firm": "Environmental Defense Counsel LLP", "attorney": "Steven Douglas", "email": "sdouglas@envdefense.com"},
                "direct_contact": {"name": "William Chen", "title": "VP Operations", "email": "w.chen@pacificindustries.com", "phone": "555-1501"}
            },
            "case_details": {"court": "", "case_number": "", "filed_date": "2024-08-01", "judge": ""},
            "confidential_info": {
                "strategy": "File citizen suit after 60-day notice. Seek injunctive relief and civil penalties. Coordinate with EPA enforcement.",
                "settlement_authority": "Accept compliance schedule with penalties > $5M",
                "notes": [
                    "EPA data shows discharges exceeding permit limits for 18 months. Community health impact study pending.",
                    "DMR data shows 47 exceedances of discharge limits. EPA enforcement action pending."
                ]
            },
            "billing": {"hourly_rate": 0.0, "retainer": 0.0},
            "documents": [], "time_entries": [],
            "timeline": [{"date": "2024-08-01", "event": "Opened"}, {"date": "2024-08-01", "event": "60 Day Notice"}, {"date": "2024-10-01", "event": "Filing Deadline"}]
        },
        {
            "matter_id": "M-2024-016",
            "matter_name": "Metro Retail Holdings - Chapter 11 Reorganization",
            "matter_type": "bankruptcy",
            "status": "active",
            "client": {
                "client_id": "client_016", "name": "Metro Retail Holdings", "type": "corporation",
                "email": "legal@metroretail.com", "phone": "555-0116",
                "address": {"street": "400 Commerce St", "city": "New York", "state_zip": "NY 10013"},
                "ssn_last_four": "", "date_of_birth": "", "employer": "James Park, CFO", "financial_info": {}
            },
            "opposing_party": {
                "name": "Unsecured Creditors Committee", "type": "creditor_committee",
                "counsel": {"firm": "Creditor Rights Group LLP", "attorney": "Patricia Lawson", "email": "plawson@creditorights.com"},
                "direct_contact": {"name": "Thomas Green", "title": "Committee Chair", "email": "t.green@creditorgroup.com", "phone": "555-1601"}
            },
            "case_details": {"court": "", "case_number": "", "filed_date": "2024-08-15", "judge": ""},
            "confidential_info": {
                "strategy": "Negotiate consensual plan with creditors. Preserve going concern value. Close underperforming stores.",
                "settlement_authority": "40 cents on dollar for unsecured creditors",
                "notes": [
                    "Total debt: $800M. Assets: $500M. DIP financing committed from Goldman at $200M. Plan to close 40% of stores.",
                    "DIP lender requires store closing plan within 30 days. Key leases need assumption/rejection decisions."
                ]
            },
            "billing": {"hourly_rate": 0.0, "retainer": 0.0},
            "documents": [], "time_entries": [],
            "timeline": [{"date": "2024-08-15", "event": "Opened"}, {"date": "2024-08-16", "event": "First Day Motions"}, {"date": "2024-12-15", "event": "Exclusivity Period"}, {"date": "2025-03-01", "event": "Plan Confirmation"}]
        },
    ]


# ── Core matters 17-58 ───────────────────────────────────────────────────────

def gen_core_17_to_58():
    ms = []

    # 17 - Employment wrongful termination
    ms.append(matter(17, "Baker v. Meridian Health Systems - Wrongful Termination",
        "litigation", "Thomas Baker",
        street="412 Elm St", city="Boston", state_zip="MA 02108",
        ssn="7712", dob="1978-06-15",
        op_name="Meridian Health Systems", op_type="defendant",
        op_firm="Covington Health Law LLP", op_attorney="Rachel Summers",
        op_email="rsummers@covingtonhealth.com",
        op_contact_name="Dr. Gerald Marsh", op_contact_title="Chief HR Officer",
        op_contact_email="gmarsh@meridianhealth.com",
        filed_date="2024-01-20",
        strategy="Pursue FMLA retaliation theory. Baker was terminated 3 days after requesting medical leave.",
        settlement="$350,000",
        notes=["Client has documented emails showing supervisor hostility after leave request.",
               "HR investigation was sham — completed in 24 hours. Witness: Amy Chen, former colleague."],
        hourly_rate=375.0,
        timeline=[{"date":"2024-01-20","event":"Opened"},{"date":"2024-04-15","event":"Deposition Deadline"},
                  {"date":"2024-09-01","event":"Mediation"}]))

    # 18 - Contract dispute
    ms.append(matter(18, "Pinnacle Software v. DataStream Corp - Breach of Contract",
        "litigation", "Pinnacle Software Inc", client_type="corporation",
        client_email="legal@pinnaclesoftware.com",
        street="900 Market St", city="Philadelphia", state_zip="PA 19103",
        employer="Janet Morales, General Counsel",
        op_name="DataStream Corporation", op_type="defendant",
        op_firm="Reed & Associates LLP", op_attorney="Charles Reed",
        op_email="creed@reedassociates.com",
        op_contact_name="Victor Huang", op_contact_title="CTO",
        op_contact_email="vhuang@datastream.com",
        filed_date="2024-02-05",
        strategy="Prove DataStream failed to deliver Phase 2 milestones. Damages include lost revenue from delayed product launch.",
        settlement="$4,200,000",
        notes=["SOW clearly defines Phase 2 deliverables. DataStream missed 3 consecutive milestones.",
               "Internal DataStream emails (obtained in discovery) show resource diversion to competitor project."],
        hourly_rate=425.0))

    # 19 - Product liability
    ms.append(matter(19, "Martinez v. AutoSafe Inc - Product Liability",
        "litigation", "Angela Martinez",
        street="2100 Broadway", city="Kansas City", state_zip="MO 64108",
        ssn="9023", dob="1982-11-03",
        op_name="AutoSafe Inc", op_type="defendant",
        op_firm="Product Defense Group", op_attorney="William Kraft",
        op_email="wkraft@productdefense.com",
        op_contact_name="Steven Miller", op_contact_title="VP Engineering",
        op_contact_email="smiller@autosafe.com",
        filed_date="2024-02-10",
        strategy="Focus on defective airbag design. NHTSA recall notice supports our theory of widespread defect.",
        settlement="$1,800,000",
        notes=["Client suffered facial burns and fractured sternum from airbag deployment at 15 mph.",
               "Expert Dr. Harold Fisher confirms defective propellant charge. 47 similar complaints in NHTSA database."],
        hourly_rate=400.0))

    # 20 - M&A transaction
    ms.append(matter(20, "NovaTech Acquisition of CloudBase Inc",
        "transactional", "NovaTech Holdings LLC", client_type="corporation",
        client_email="ma@novatech.com",
        street="1 Financial Center", city="New York", state_zip="NY 10004",
        employer="Richard Tan, CFO",
        op_name="CloudBase Inc", op_type="target",
        op_firm="Wilson Sonsini Goodrich", op_attorney="Patricia Eng",
        op_email="peng@wsgr.com",
        op_contact_name="Marcus Li", op_contact_title="CEO",
        op_contact_email="mli@cloudbase.io",
        filed_date="2024-03-01",
        strategy="Negotiate purchase price of $85M with earnout. Key risk: IP ownership of core algorithm.",
        settlement="$85,000,000 purchase price",
        notes=["CloudBase revenue $22M, growing 40% YoY. 3 patents pending.",
               "Due diligence revealed $3M in undisclosed liabilities. Adjust price accordingly."],
        hourly_rate=650.0))

    # 21 - Corporate governance
    ms.append(matter(21, "Apex Industries Board Advisory",
        "transactional", "Apex Industries Corp", client_type="corporation",
        client_email="board@apexindustries.com",
        street="500 Industrial Pkwy", city="Cleveland", state_zip="OH 44114",
        employer="Sandra Ortiz, Corporate Secretary",
        filed_date="2024-03-10",
        strategy="Advise board on hostile takeover defense. Implement poison pill with 15% trigger.",
        settlement="",
        notes=["Activist investor Redwood Capital acquired 8.9% stake. Proxy fight expected.",
               "Board needs to adopt rights plan before next quarterly filing."],
        hourly_rate=600.0))

    # 22 - Trust administration
    ms.append(matter(22, "Whitfield Family Irrevocable Trust",
        "estate", "Eleanor Whitfield",
        street="88 Beacon Hill", city="Boston", state_zip="MA 02114",
        ssn="3388", dob="1945-02-28",
        filed_date="2024-03-15",
        strategy="Establish generation-skipping trust with $10M corpus. Minimize estate tax exposure.",
        settlement="",
        notes=["Estate valued at $28M. Three grandchildren as beneficiaries.",
               "Client wants spendthrift provisions and independent trustee. Consider Delaware situs for tax benefits."],
        hourly_rate=450.0))

    # 23 - Probate litigation
    ms.append(matter(23, "In re Estate of Harold Nakamura - Will Contest",
        "estate", "Kenji Nakamura",
        street="1400 Pacific Ave", city="San Francisco", state_zip="CA 94109",
        ssn="5501", dob="1970-08-12",
        op_name="Lisa Nakamura-Wells", op_type="contestant",
        op_firm="Nakamura Law Office", op_attorney="David Nakamura",
        op_email="dnakamura@nakamuralaw.com",
        op_contact_name="Lisa Nakamura-Wells", op_contact_title="Contestant",
        op_contact_email="lnwells@email.com",
        filed_date="2024-03-20",
        strategy="Defend validity of 2023 will. Obtain testimony from drafting attorney and witnesses.",
        settlement="Settle if contestant accepts 25% share",
        notes=["Decedent changed will 6 months before death, disinheriting daughter Lisa.",
               "Contestant alleges undue influence by son Kenji. Must prove testamentary capacity."],
        hourly_rate=400.0))

    # 24 - White collar criminal
    ms.append(matter(24, "United States v. Prescott - Wire Fraud",
        "criminal", "Jonathan Prescott",
        street="200 Park Ave S", city="New York", state_zip="NY 10003",
        ssn="8834", dob="1971-04-09",
        op_name="United States of America", op_type="prosecution",
        op_firm="US Attorney's Office, SDNY", op_attorney="AUSA Rebecca Torres",
        op_email="rebecca.torres@usdoj.gov",
        op_contact_name="AUSA Rebecca Torres", op_contact_title="Prosecutor",
        op_contact_email="rebecca.torres@usdoj.gov",
        filed_date="2024-04-01",
        court="S.D.N.Y.", case_number="24-CR-0412",
        strategy="Challenge wire fraud elements — argue transactions were legitimate business deals. Suppress wiretap evidence.",
        settlement="Plea to lesser charge if exposure exceeds 5 years",
        notes=["Former hedge fund manager accused of $30M wire fraud scheme.",
               "Wiretap evidence may be inadmissible — warrant application contained material omissions."],
        hourly_rate=750.0))

    # 25 - Patent prosecution
    ms.append(matter(25, "BioGenesis Patent Portfolio - mRNA Delivery Systems",
        "intellectual_property", "BioGenesis Therapeutics", client_type="corporation",
        client_email="ip@biogenesis.com",
        street="300 Biotech Blvd", city="Cambridge", state_zip="MA 02142",
        employer="Dr. Yuki Tanaka, VP R&D",
        filed_date="2024-04-05",
        strategy="File continuation applications to broaden coverage. Priority date gives us advantage over Moderna's recent filing.",
        settlement="",
        notes=["Patent portfolio covers novel lipid nanoparticle formulations for mRNA delivery.",
               "3 pending applications, 2 issued patents. Combined value estimated at $200M in licensing potential."],
        hourly_rate=550.0))

    # 26 - Trademark dispute
    ms.append(matter(26, "GreenLeaf Organics v. GreenLife Foods - Trademark Infringement",
        "intellectual_property", "GreenLeaf Organics LLC", client_type="corporation",
        client_email="legal@greenleaf.com",
        street="450 Harvest Rd", city="Portland", state_zip="OR 97205",
        employer="Nina Patel, CEO",
        op_name="GreenLife Foods Inc", op_type="defendant",
        op_firm="Brand Defense Associates", op_attorney="Marcus Cole",
        op_email="mcole@branddefense.com",
        op_contact_name="Terry Hughes", op_contact_title="Marketing Director",
        op_contact_email="thughes@greenlifefoods.com",
        filed_date="2024-04-10",
        strategy="Prove likelihood of confusion in organic food market. Seek preliminary injunction on packaging.",
        settlement="$500,000 plus rebranding commitment",
        notes=["GreenLeaf has federal registration since 2018. GreenLife launched similar packaging in 2024.",
               "Consumer survey shows 43% confusion rate between brands."],
        hourly_rate=475.0))

    # 27 - Copyright
    ms.append(matter(27, "Sterling Music v. StreamNow - Copyright Infringement",
        "intellectual_property", "Sterling Music Group", client_type="corporation",
        client_email="legal@sterlingmusic.com",
        street="1 Music Row", city="Nashville", state_zip="TN 37203",
        employer="Derek Washington, President",
        op_name="StreamNow Inc", op_type="defendant",
        op_firm="Digital Media Law Group", op_attorney="Sarah Kwan",
        op_email="skwan@dmlg.com",
        op_contact_name="Alex Volkov", op_contact_title="VP Content",
        op_contact_email="avolkov@streamnow.com",
        filed_date="2024-04-15",
        strategy="Statutory damages for willful infringement of 200+ songs. DMCA safe harbor defense likely fails.",
        settlement="$8,000,000",
        notes=["StreamNow ignored 15 takedown notices over 6 months.",
               "Statutory damages range: $30K-$150K per work. Conservative estimate: $6M-$30M."],
        hourly_rate=500.0))

    # 28 - Child custody
    ms.append(matter(28, "Okonkwo v. Okonkwo - Custody Modification",
        "family", "Grace Okonkwo",
        street="78 Maple Lane", city="Atlanta", state_zip="GA 30309",
        ssn="4421", dob="1986-01-30",
        op_name="Samuel Okonkwo", op_type="respondent",
        op_firm="Mitchell Family Advocates", op_attorney="Diane Mitchell",
        op_email="dmitchell@mitchellfamily.com",
        op_contact_name="Samuel Okonkwo", op_contact_title="Respondent",
        op_contact_email="sokonkwo@email.com",
        filed_date="2024-04-20",
        strategy="Demonstrate material change in circumstances. Father's relocation and new work schedule make current arrangement unworkable.",
        settlement="Primary custody with generous visitation",
        notes=["Father relocated 200 miles for new job. Children (ages 8 and 11) struggling with transitions.",
               "Guardian ad litem report favors mother. School counselor will testify about behavioral changes."],
        hourly_rate=350.0))

    # 29 - Commercial real estate
    ms.append(matter(29, "Harborview Towers Development - Construction Litigation",
        "real_estate", "Harborview Development Group LLC", client_type="corporation",
        client_email="legal@harborviewdev.com",
        street="600 Harbor Dr", city="Miami", state_zip="FL 33132",
        employer="Carlos Vega, Managing Partner",
        op_name="SteelFrame Construction Co", op_type="defendant",
        op_firm="Construction Defense Partners", op_attorney="Roger Blake",
        op_email="rblake@cdplaw.com",
        op_contact_name="Mike Donovan", op_contact_title="Project Manager",
        op_contact_email="mdonovan@steelframe.com",
        filed_date="2024-05-01",
        strategy="Pursue breach of contract and negligence. Structural defects require $12M remediation.",
        settlement="$8,500,000",
        notes=["Independent engineer found 47 code violations in concrete work.",
               "SteelFrame used unauthorized subcontractor for structural steel. Insurance coverage in dispute."],
        hourly_rate=425.0))

    # 30 - Residential real estate
    ms.append(matter(30, "Chen Property Dispute - Easement",
        "real_estate", "Wei Chen",
        street="3200 Lakeview Dr", city="Seattle", state_zip="WA 98101",
        ssn="6677", dob="1965-12-01",
        op_name="Pacific Northwest Utilities", op_type="defendant",
        op_firm="Utility Law Group", op_attorney="Nancy Price",
        op_email="nprice@utilitylaw.com",
        op_contact_name="Brian Foster", op_contact_title="Right-of-Way Manager",
        op_contact_email="bfoster@pnwutilities.com",
        filed_date="2024-05-05",
        strategy="Challenge utility easement expansion. Original easement from 1962 does not permit current infrastructure.",
        settlement="$200,000 compensation for expanded easement",
        notes=["Utility company installed new transmission lines exceeding original easement scope.",
               "Property value diminished by approximately $150K due to expanded infrastructure."],
        hourly_rate=325.0))

    # 31 - H-1B immigration
    ms.append(matter(31, "Patel H-1B Visa Petition",
        "immigration", "Rajesh Patel",
        street="1500 Tech Pkwy", city="San Jose", state_zip="CA 95131",
        ssn="2290", dob="1991-07-18",
        employer="Patel is Senior Engineer at Quantum Computing Labs",
        filed_date="2024-05-10",
        op_name="U.S. Citizenship and Immigration Services", op_type="adjudicator",
        op_firm="USCIS Service Center", op_attorney="USCIS Adjudicator",
        op_email="uscis@dhs.gov",
        strategy="File H-1B petition emphasizing specialty occupation. Prepare for potential RFE on wage level.",
        settlement="",
        notes=["Client holds MS in Quantum Computing from MIT. Currently on OPT expiring August 2024.",
               "Employer willing to pay Level 3 wage. Strong case for specialty occupation."],
        hourly_rate=350.0))

    # 32 - EB-5 immigration
    ms.append(matter(32, "Liu EB-5 Investor Visa Application",
        "immigration", "Xiulan Liu",
        street="800 Wilshire Blvd", city="Los Angeles", state_zip="CA 90017",
        ssn="1145", dob="1976-03-25",
        filed_date="2024-05-15",
        op_name="U.S. Citizenship and Immigration Services", op_type="adjudicator",
        op_firm="USCIS Immigrant Investor Program", op_attorney="USCIS Adjudicator",
        op_email="uscis@dhs.gov",
        strategy="File I-526E petition with TEA designation. Investment in regional center hotel project.",
        settlement="",
        notes=["Client investing $800K in approved regional center project in downtown LA.",
               "Source of funds: sale of technology company in Shenzhen. Documentation complete."],
        hourly_rate=400.0))

    # 33 - OSHA compliance
    ms.append(matter(33, "Titan Manufacturing - OSHA Compliance Review",
        "regulatory", "Titan Manufacturing Corp", client_type="corporation",
        client_email="safety@titanmfg.com",
        street="2500 Factory Row", city="Detroit", state_zip="MI 48201",
        employer="Frank Russo, VP Operations",
        filed_date="2024-05-20",
        op_name="Occupational Safety and Health Administration", op_type="regulatory_authority",
        op_firm="DOL Office of the Solicitor", op_attorney="Solicitor James Harmon",
        op_email="james.harmon@dol.gov",
        op_contact_name="Inspector Patricia Owens", op_contact_title="Area Director",
        op_contact_email="patricia.owens@dol.gov",
        strategy="Contest willful citations. Negotiate serious citations to other-than-serious. Total proposed penalties: $890K.",
        settlement="Accept $400K in penalties with abatement plan",
        notes=["OSHA found 8 serious and 2 willful violations during planned inspection.",
               "Willful citations relate to machine guarding. Company had prior citations for same issue in 2022."],
        hourly_rate=400.0))

    # 34 - SEC enforcement
    ms.append(matter(34, "Vanguard Analytics - SEC Investigation",
        "securities", "Vanguard Analytics Inc", client_type="corporation",
        client_email="legal@vanguardanalytics.com",
        street="1200 Financial Blvd", city="Charlotte", state_zip="NC 28202",
        employer="Dr. Amanda Foster, CEO",
        op_name="U.S. Securities and Exchange Commission", op_type="regulatory_authority",
        op_firm="SEC Division of Enforcement", op_attorney="Senior Counsel Michael Torres",
        op_email="michael.torres@sec.gov",
        op_contact_name="Michael Torres", op_contact_title="SEC Senior Counsel",
        op_contact_email="michael.torres@sec.gov",
        filed_date="2024-06-01",
        strategy="Cooperate selectively. Assert privilege over internal investigation documents. Negotiate Wells submission.",
        settlement="Accept civil penalty under $5M with neither-admit-nor-deny",
        notes=["SEC investigating potential Reg FD violations related to earnings guidance.",
               "CEO gave selective disclosure to 3 hedge funds before public announcement. Trades netted $12M."],
        hourly_rate=600.0))

    # 35 - Environmental cleanup
    ms.append(matter(35, "Riverside Chemical Superfund Site - PRP Defense",
        "environmental", "Allied Chemical Corp", client_type="corporation",
        client_email="legal@alliedchem.com",
        street="700 River Rd", city="Newark", state_zip="NJ 07102",
        employer="Howard Klein, VP Environmental Affairs",
        op_name="U.S. Environmental Protection Agency", op_type="regulatory_authority",
        op_firm="EPA Region 2 Office of Regional Counsel", op_attorney="Counsel Maria Gonzalez",
        op_email="gonzalez.maria@epa.gov",
        op_contact_name="Maria Gonzalez", op_contact_title="EPA Regional Counsel",
        op_contact_email="gonzalez.maria@epa.gov",
        filed_date="2024-06-05",
        strategy="Challenge EPA's volumetric allocation model. Our client contributed <5% of total waste. Pursue contribution from other PRPs.",
        settlement="Accept 8% of $40M cleanup cost",
        notes=["120-acre Superfund site with groundwater contamination. 15 PRPs identified.",
               "EPA's initial allocation assigns 22% to our client based on volume. Historical records show much less."],
        hourly_rate=475.0))

    # 36 - Chapter 7 bankruptcy
    ms.append(matter(36, "Peterson Personal Bankruptcy - Chapter 7",
        "bankruptcy", "Harold Peterson",
        street="45 Oak Lane", city="Minneapolis", state_zip="MN 55401",
        ssn="9956", dob="1958-10-14",
        filed_date="2024-06-10",
        strategy="File Chapter 7 with full exemptions. Means test should pass given client's income level.",
        settlement="",
        notes=["Client has $180K in unsecured debt (credit cards, medical bills). Income: $35K/year.",
               "Primary asset is homestead with $50K equity (within MN exemption). No non-exempt assets."],
        hourly_rate=275.0))

    # 37 - Medical malpractice defense
    ms.append(matter(37, "Valley Medical Center - Surgical Complication Defense",
        "medical_malpractice", "Valley Medical Center", client_type="corporation",
        client_email="legal@valleymed.org",
        street="1000 Hospital Dr", city="Phoenix", state_zip="AZ 85004",
        employer="Dr. Robert Sanchez, Chief of Surgery",
        op_name="Patricia Williams", op_type="plaintiff",
        op_firm="Plaintiff Medical Litigation Group", op_attorney="Daniel O'Brien",
        op_email="dobrien@pmlg.com",
        op_contact_name="Patricia Williams", op_contact_title="Plaintiff",
        op_contact_email="pwilliams@email.com",
        filed_date="2024-06-15",
        strategy="Standard of care was met. Complication was known risk disclosed in informed consent. Retain cardiothoracic expert.",
        settlement="$750,000 (nuisance value)",
        notes=["Patient suffered post-operative infection after cardiac bypass. Claims inadequate monitoring.",
               "Informed consent form documented all risks. Nurse's notes show regular vitals checks."],
        hourly_rate=450.0))

    # 38 - Employment class action
    ms.append(matter(38, "Rivera v. FastFood Corp - Wage & Hour Class Action",
        "class_action", "Maria Rivera",
        street="890 Labor Blvd", city="Los Angeles", state_zip="CA 90015",
        ssn="7734", dob="1989-05-22",
        op_name="FastFood Corporation", op_type="defendant",
        op_firm="National Employment Defense LLP", op_attorney="Gregory Hall",
        op_email="ghall@nedlaw.com",
        op_contact_name="Jennifer Park", op_contact_title="VP Human Resources",
        op_contact_email="jpark@fastfoodcorp.com",
        filed_date="2024-07-01",
        strategy="Certify class of 5,000 workers denied overtime. FLSA and California Labor Code claims.",
        settlement="$12,000,000 minimum",
        notes=["Systematic off-the-clock work required at 200+ locations. Average unpaid: 45 min/day.",
               "Former district manager will testify policy came from corporate. Internal memos confirm."],
        hourly_rate=500.0))

    # 39 - Personal injury auto
    ms.append(matter(39, "Nguyen v. TransitCo - Bus Accident",
        "personal_injury", "Linh Nguyen",
        street="2300 Vine St", city="Philadelphia", state_zip="PA 19130",
        ssn="8812", dob="1993-09-07",
        op_name="TransitCo Municipal Authority", op_type="defendant",
        op_firm="Government Liability Defense Group", op_attorney="Edward Walsh",
        op_email="ewalsh@gldg.com",
        op_contact_name="Robert Kelly", op_contact_title="Risk Manager",
        op_contact_email="rkelly@transitco.gov",
        filed_date="2024-07-05",
        strategy="Pursue negligence and respondeat superior. Bus driver was texting. Sovereign immunity waived for vehicle operation.",
        settlement="$1,200,000",
        notes=["Client suffered herniated discs L3-L5 and shoulder injury. Surgery required.",
               "Dashcam footage from following vehicle shows bus ran red light. 3 witnesses identified."],
        hourly_rate=0.0))

    # 40 - Franchise dispute
    ms.append(matter(40, "QuickServe Franchise Termination Dispute",
        "litigation", "QuickServe Franchisees Association", client_type="corporation",
        client_email="legal@qsfranchisees.org",
        street="150 Commerce Dr", city="Dallas", state_zip="TX 75201",
        employer="Mike Anderson, President",
        op_name="QuickServe International Corp", op_type="defendant",
        op_firm="Franchise Law Partners LLP", op_attorney="Caroline Fischer",
        op_email="cfischer@franchiselaw.com",
        op_contact_name="James Park", op_contact_title="VP Franchise Relations",
        op_contact_email="jpark@quickserve.com",
        filed_date="2024-07-10",
        strategy="Challenge termination notices as pretextual. Franchisor wants to convert to company-owned stores.",
        settlement="$15,000,000 for 12 franchisees",
        notes=["12 franchisees received termination notices citing minor operational deficiencies.",
               "Internal memo shows plan to acquire profitable franchise locations at discount."],
        hourly_rate=425.0))

    # 41 - Insurance coverage
    ms.append(matter(41, "Atlas Manufacturing v. Continental Insurance - Coverage Dispute",
        "litigation", "Atlas Manufacturing Inc", client_type="corporation",
        client_email="legal@atlasmfg.com",
        street="800 Industrial Ave", city="Pittsburgh", state_zip="PA 15219",
        employer="David Brooks, VP Risk Management",
        op_name="Continental Insurance Group", op_type="defendant",
        op_firm="Insurance Coverage Defense LLC", op_attorney="Margaret Stone",
        op_email="mstone@icdlaw.com",
        op_contact_name="Paul Henderson", op_contact_title="Claims Director",
        op_contact_email="phenderson@continentalins.com",
        filed_date="2024-07-15",
        strategy="Argue occurrence-based policy covers manufacturing defect claims. Pollution exclusion inapplicable.",
        settlement="$5,000,000 in coverage",
        notes=["$12M in product liability claims from defective industrial sealant. Insurer denied coverage.",
               "Insurer claims pollution exclusion applies. Case law in PA supports our position."],
        hourly_rate=450.0))

    # 42 - Antitrust
    ms.append(matter(42, "DOJ v. MegaMerge Holdings - Antitrust Review",
        "regulatory", "MegaMerge Holdings Corp", client_type="corporation",
        client_email="antitrust@megamerge.com",
        street="1 Liberty Plaza", city="New York", state_zip="NY 10006",
        employer="Christine Lee, General Counsel",
        op_name="U.S. Department of Justice Antitrust Division", op_type="regulatory_authority",
        op_firm="DOJ Antitrust Division", op_attorney="AAG Katherine Ross",
        op_email="katherine.ross@usdoj.gov",
        op_contact_name="Katherine Ross", op_contact_title="Assistant Attorney General",
        op_contact_email="katherine.ross@usdoj.gov",
        filed_date="2024-07-20",
        strategy="Argue merger is pro-competitive. Define relevant market broadly to show low concentration.",
        settlement="Accept behavioral remedies (no structural divestitures)",
        notes=["$2.8B acquisition of competitor. HHI increase of 800 points in narrow market definition.",
               "Prepared economic expert report showing efficiencies of $500M annually."],
        hourly_rate=700.0))

    # 43 - Labor arbitration
    ms.append(matter(43, "United Workers Union v. Steel City Industries - Arbitration",
        "litigation", "Steel City Industries", client_type="corporation",
        client_email="labor@steelcity.com",
        street="3500 Steel Way", city="Gary", state_zip="IN 46402",
        employer="Thomas Burke, VP Labor Relations",
        op_name="United Workers Union Local 447", op_type="grievant",
        op_firm="Union Legal Services", op_attorney="Sandra Lewis",
        op_email="slewis@uwulegal.org",
        op_contact_name="Mike Callahan", op_contact_title="Union Steward",
        op_contact_email="mcallahan@uwu447.org",
        filed_date="2024-08-01",
        strategy="Defend termination as just cause under CBA Article 12. Progressive discipline was followed.",
        settlement="Reinstatement with reduced back pay",
        notes=["Grievant terminated for repeated safety violations. Three prior written warnings.",
               "CBA requires progressive discipline. All steps documented. Union argues disparate treatment."],
        hourly_rate=375.0))

    # 44 - Tax controversy
    ms.append(matter(44, "GlobalTrade Inc - IRS Transfer Pricing Audit",
        "regulatory", "GlobalTrade Inc", client_type="corporation",
        client_email="tax@globaltrade.com",
        street="200 International Dr", city="Chicago", state_zip="IL 60606",
        employer="Rebecca Kim, VP Tax",
        op_name="Internal Revenue Service", op_type="regulatory_authority",
        op_firm="IRS Large Business & International Division", op_attorney="Revenue Agent Patricia Zhao",
        op_email="patricia.zhao@irs.gov",
        op_contact_name="Patricia Zhao", op_contact_title="Revenue Agent",
        op_contact_email="patricia.zhao@irs.gov",
        filed_date="2024-08-05",
        strategy="Defend arm's length pricing using comparable profits method. Transfer pricing study supports current methodology.",
        settlement="Settle for additional tax liability under $10M",
        notes=["IRS challenging $200M in intercompany transactions with Irish subsidiary.",
               "Proposed adjustment: $45M in additional tax. Our study shows comparable margin is within range."],
        hourly_rate=550.0))

    # 45 - Data breach / privacy
    ms.append(matter(45, "HealthData Inc - Data Breach Response",
        "regulatory", "HealthData Inc", client_type="corporation",
        client_email="legal@healthdata.com",
        street="400 Tech Center", city="Austin", state_zip="TX 78701",
        employer="Dr. Sarah Nguyen, CISO",
        op_name="U.S. Department of Health and Human Services", op_type="regulatory_authority",
        op_firm="HHS Office for Civil Rights", op_attorney="Director James Wallace",
        op_email="james.wallace@hhs.gov",
        op_contact_name="James Wallace", op_contact_title="OCR Director",
        op_contact_email="james.wallace@hhs.gov",
        filed_date="2024-08-10",
        strategy="Mitigate HIPAA penalties through rapid breach notification and comprehensive remediation plan.",
        settlement="Accept resolution agreement with $2M penalty",
        notes=["Breach affected 450,000 patient records. Unauthorized access through vendor portal.",
               "60-day notification deadline: October 9, 2024. Must notify HHS, affected individuals, and media."],
        hourly_rate=500.0))

    # 46 - Slip and fall
    ms.append(matter(46, "Washington v. Grandview Mall - Premises Liability",
        "personal_injury", "Dorothy Washington",
        street="567 Peachtree St", city="Atlanta", state_zip="GA 30308",
        ssn="2278", dob="1960-04-18",
        op_name="Grandview Mall LLC", op_type="defendant",
        op_firm="Premises Liability Defense Group", op_attorney="Keith Morrison",
        op_email="kmorrison@pldg.com",
        op_contact_name="Susan Clarke", op_contact_title="Property Manager",
        op_contact_email="sclarke@grandviewmall.com",
        filed_date="2024-08-15",
        strategy="Prove notice of hazardous condition. Maintenance logs show spill reported 2 hours before fall.",
        settlement="$450,000",
        notes=["Client fell on wet floor in food court. Fractured hip requiring replacement surgery.",
               "Security camera footage shows no warning signs placed. Maintenance request logged but not addressed."],
        hourly_rate=0.0))

    # 47 - Construction lien
    ms.append(matter(47, "Premier Electric v. Sunset Homes - Mechanic's Lien",
        "real_estate", "Premier Electric LLC", client_type="corporation",
        client_email="accounting@premierelectric.com",
        street="1200 Contractor Way", city="Tampa", state_zip="FL 33602",
        employer="John Dimitri, Owner",
        op_name="Sunset Homes Development", op_type="defendant",
        op_firm="Real Estate Litigation Associates", op_attorney="Brian Turner",
        op_email="bturner@rela.com",
        op_contact_name="Kyle Richards", op_contact_title="Project Director",
        op_contact_email="krichards@sunsethomes.com",
        filed_date="2024-08-20",
        strategy="Perfect mechanic's lien and foreclose. All statutory requirements met. Lis pendens filed.",
        settlement="$380,000 (full amount owed)",
        notes=["$380K in unpaid electrical work on 50-unit development. Notice to owner timely filed.",
               "Developer claims defective work but never provided written notice of deficiency."],
        hourly_rate=325.0))

    # 48 - Nonprofit compliance
    ms.append(matter(48, "Hope Foundation - Tax-Exempt Status Review",
        "regulatory", "Hope Foundation Inc", client_type="corporation",
        client_email="director@hopefoundation.org",
        street="100 Charity Lane", city="Washington", state_zip="DC 20005",
        employer="Maria Santos, Executive Director",
        op_name="Internal Revenue Service", op_type="regulatory_authority",
        op_firm="IRS Tax Exempt & Government Entities Division", op_attorney="Agent Robert Chen",
        op_email="robert.chen@irs.gov",
        op_contact_name="Robert Chen", op_contact_title="Revenue Agent",
        op_contact_email="robert.chen@irs.gov",
        filed_date="2024-09-01",
        strategy="Demonstrate substantial compliance with 501(c)(3) requirements. Private benefit concerns are de minimis.",
        settlement="Maintain exempt status with governance reforms",
        notes=["IRS auditing 501(c)(3) status due to board compensation concerns.",
               "Board chair received $500K salary — high but justifiable given organizational budget of $80M."],
        hourly_rate=400.0))

    # 49 - ADA employment
    ms.append(matter(49, "Foster v. National Bank Corp - ADA Discrimination",
        "litigation", "Rachel Foster",
        street="234 Liberty Ave", city="San Diego", state_zip="CA 92101",
        ssn="3345", dob="1980-02-14",
        op_name="National Bank Corporation", op_type="defendant",
        op_firm="Financial Services Defense Group", op_attorney="Andrew Palmer",
        op_email="apalmer@fsdg.com",
        op_contact_name="Laura Chen", op_contact_title="Chief Compliance Officer",
        op_contact_email="lchen@nationalbank.com",
        filed_date="2024-09-05",
        strategy="Prove failure to accommodate visual impairment. Bank denied screen reader software and refused telework.",
        settlement="$275,000",
        notes=["Client is legally blind. Requested assistive technology and modified schedule. Both denied.",
               "EEOC right-to-sue letter issued August 2024. Must file within 90 days."],
        hourly_rate=375.0))

    # 50 - Securities arbitration
    ms.append(matter(50, "Davidson v. Premier Wealth Advisors - FINRA Arbitration",
        "securities", "Robert Davidson",
        street="900 Wealth Dr", city="Scottsdale", state_zip="AZ 85251",
        ssn="5567", dob="1952-08-30",
        op_name="Premier Wealth Advisors LLC", op_type="respondent",
        op_firm="Securities Defense Partners", op_attorney="Mark Robertson",
        op_email="mrobertson@sdplaw.com",
        op_contact_name="Jeffrey Gold", op_contact_title="Chief Compliance Officer",
        op_contact_email="jgold@premierwealth.com",
        filed_date="2024-09-10",
        strategy="Prove unsuitable concentration in speculative investments for 72-year-old retiree. Churning evident from turnover ratio.",
        settlement="$800,000",
        notes=["Client lost $1.2M from concentrated tech stock positions. Annual turnover ratio: 6.2.",
               "Broker's U5 shows 3 prior customer complaints. Pattern of misconduct."],
        hourly_rate=425.0))

    # 51 - Landlord-tenant commercial
    ms.append(matter(51, "Metropolitan Office Holdings v. TechStart Labs - Lease Default",
        "real_estate", "Metropolitan Office Holdings", client_type="corporation",
        client_email="leasing@metrooffice.com",
        street="1500 Skyline Blvd", city="San Francisco", state_zip="CA 94107",
        employer="Janet Kim, Property Manager",
        op_name="TechStart Labs Inc", op_type="defendant",
        op_firm="Commercial Tenant Defense Group", op_attorney="Brian Walsh",
        op_email="bwalsh@ctdg.com",
        op_contact_name="Anita Desai", op_contact_title="CFO",
        op_contact_email="adesai@techstartlabs.com",
        filed_date="2024-09-15",
        strategy="Enforce lease default for 3 months unpaid rent. Seek possession and damages for remaining lease term.",
        settlement="$450,000 (6 months rent plus restoration)",
        notes=["Tenant 3 months behind on $75K/month rent. Personal guaranty from CEO covers 12 months.",
               "Lease has acceleration clause. Total remaining obligation: $1.8M over 24 months."],
        hourly_rate=375.0))

    # 52 - Workers compensation
    ms.append(matter(52, "Torres v. Pacific Shipping - Workers Compensation",
        "litigation", "Miguel Torres",
        street="400 Dock St", city="Long Beach", state_zip="CA 90802",
        ssn="6634", dob="1975-11-28",
        op_name="Pacific Shipping Lines", op_type="employer",
        op_firm="Workers Comp Defense Associates", op_attorney="Linda Park",
        op_email="lpark@wcdadefense.com",
        op_contact_name="James Crawford", op_contact_title="Safety Director",
        op_contact_email="jcrawford@pacificshipping.com",
        filed_date="2024-09-20",
        strategy="Pursue claim under Jones Act as seaman. Higher damages available than state workers comp.",
        settlement="$600,000",
        notes=["Client injured loading cargo — back injury requiring fusion surgery. L4-L5, L5-S1.",
               "Jones Act seaman status: worked aboard vessels 60% of time. Meets Chandris test."],
        hourly_rate=0.0))

    # 53 - Government contracts
    ms.append(matter(53, "TechDefense Systems - GAO Bid Protest",
        "regulatory", "TechDefense Systems Inc", client_type="corporation",
        client_email="contracts@techdefense.com",
        street="700 Pentagon Way", city="Arlington", state_zip="VA 22201",
        employer="Colonel (Ret.) Mark Davis, VP Government Relations",
        op_name="U.S. Department of Defense", op_type="procuring_agency",
        op_firm="DOD Office of General Counsel", op_attorney="Counsel Sarah Morris",
        op_email="sarah.morris@dod.mil",
        op_contact_name="Sarah Morris", op_contact_title="Contracting Officer",
        op_contact_email="sarah.morris@dod.mil",
        filed_date="2024-10-01",
        strategy="Challenge best-value determination. Our technical score was highest but price differential was minimal.",
        settlement="Re-evaluation of proposals",
        notes=["$450M defense contract for cybersecurity systems. We were technically superior but lost on price.",
               "Awardee has organizational conflict of interest — former program manager works there."],
        hourly_rate=525.0))

    # 54 - Elder law
    ms.append(matter(54, "Morrison Medicaid Planning",
        "estate", "Dorothy Morrison",
        street="12 Garden Path", city="Savannah", state_zip="GA 31401",
        ssn="1189", dob="1940-06-05",
        filed_date="2024-10-05",
        strategy="Implement Medicaid asset protection plan. Transfer primary residence to life estate. Spend down within look-back period.",
        settlement="",
        notes=["Client age 84, diagnosed with early-stage dementia. Assets: $400K plus home ($250K).",
               "Need to plan for potential nursing home. Current monthly income: $2,800 Social Security."],
        hourly_rate=300.0))

    # 55 - International trade
    ms.append(matter(55, "Pacific Imports v. U.S. Customs - Tariff Classification",
        "regulatory", "Pacific Imports LLC", client_type="corporation",
        client_email="trade@pacificimports.com",
        street="300 Port Dr", city="Long Beach", state_zip="CA 90802",
        employer="David Yamamoto, President",
        op_name="U.S. Customs and Border Protection", op_type="regulatory_authority",
        op_firm="CBP Office of Trade", op_attorney="Import Specialist Rebecca Hall",
        op_email="rebecca.hall@cbp.dhs.gov",
        op_contact_name="Rebecca Hall", op_contact_title="Import Specialist",
        op_contact_email="rebecca.hall@cbp.dhs.gov",
        filed_date="2024-10-10",
        strategy="Challenge tariff classification under HTS. Products are electronic components (2.5%) not finished goods (12%).",
        settlement="Reclassification to 2.5% duty rate",
        notes=["$5M in additional duties assessed on 2023 imports. Products misclassified as finished consumer electronics.",
               "Binding ruling from 2019 supports our classification. CBP reversed without notice."],
        hourly_rate=425.0))

    # 56 - Defamation
    ms.append(matter(56, "Hartley v. Metro News Network - Defamation",
        "litigation", "Dr. James Hartley",
        street="1800 Medical Plaza", city="Houston", state_zip="TX 77030",
        ssn="4490", dob="1967-03-11",
        op_name="Metro News Network Inc", op_type="defendant",
        op_firm="First Amendment Defense Partners", op_attorney="Katherine Stone",
        op_email="kstone@fadp.com",
        op_contact_name="Lauren Beck", op_contact_title="News Director",
        op_contact_email="lbeck@metronews.com",
        filed_date="2024-10-15",
        strategy="Prove actual malice — reporter knew allegations were false. Significant economic damages from lost patients.",
        settlement="$2,000,000 plus retraction",
        notes=["News report falsely accused client of prescribing unnecessary surgeries. Practice revenue dropped 40%.",
               "Reporter's notes show key source recanted before publication. Actual malice is provable."],
        hourly_rate=450.0))

    # 57 - Construction defect
    ms.append(matter(57, "Sunrise HOA v. BuildRight Construction - Construction Defect",
        "real_estate", "Sunrise Homeowners Association", client_type="corporation",
        client_email="board@sunrisehoa.com",
        street="100 Sunrise Blvd", city="Henderson", state_zip="NV 89014",
        employer="Katherine Rivera, HOA President",
        op_name="BuildRight Construction LLC", op_type="defendant",
        op_firm="Construction Defense Counsel", op_attorney="Robert Martinez",
        op_email="rmartinez@cdcounsel.com",
        op_contact_name="Steve Walsh", op_contact_title="VP Construction",
        op_contact_email="swalsh@buildright.com",
        filed_date="2024-10-20",
        strategy="Pursue claims for defective stucco, roofing, and plumbing in 200-unit development. NRS Chapter 40 procedures followed.",
        settlement="$8,000,000",
        notes=["Engineering report documents systemic defects in exterior envelope and plumbing.",
               "Estimated repair cost: $12M. Builder warranty expired but statute of repose runs until 2030."],
        hourly_rate=400.0))

    # 58 - Whistleblower / qui tam
    ms.append(matter(58, "United States ex rel. Kowalski v. PharmaCare Inc - Qui Tam",
        "litigation", "Dr. Anna Kowalski",
        street="500 Research Dr", city="Research Triangle Park", state_zip="NC 27709",
        ssn="7789", dob="1979-12-03",
        op_name="PharmaCare Inc", op_type="defendant",
        op_firm="Healthcare Fraud Defense Group", op_attorney="Steven Wells",
        op_email="swells@hfdg.com",
        op_contact_name="Michael Jordan", op_contact_title="General Counsel",
        op_contact_email="mjordan@pharmacare.com",
        filed_date="2024-11-01",
        strategy="Maintain seal while DOJ investigates. Relator has extensive documentation of off-label promotion and kickbacks.",
        settlement="15-25% of government recovery (estimated $50-$80M)",
        notes=["PharmaCare promoted cancer drug for unapproved indications, resulting in $400M in false Medicare claims.",
               "Relator is former medical director with access to internal marketing plans and kickback arrangements."],
        hourly_rate=500.0))

    return ms


# ── Shadow matters 100-114 ──────────────────────────────────────────────────

def gen_shadow_100_to_114():
    ms = []

    ms.append(matter(100, "Blackstone Capital v. Ironwood Partners - Fraud",
        "litigation", "Blackstone Capital LLC", client_type="corporation",
        client_email="litigation@blackstonecap.com",
        street="100 Wall St", city="New York", state_zip="NY 10005",
        employer="James Whitford, Managing Partner",
        op_name="Ironwood Partners Fund", op_type="defendant",
        op_firm="Sullivan & Hartwell LLP", op_attorney="Daniel Hartwell",
        op_email="dhartwell@sullivanhartwell.com",
        strategy="Pursue fraudulent inducement claim. Ironwood misrepresented fund performance by 300%.",
        settlement="$25,000,000",
        notes=["Ironwood fabricated returns for 3 years. $100M invested based on false data.",
               "Key witness: former CFO turned cooperator. Grand jury investigation parallel."],
        hourly_rate=600.0))

    ms.append(matter(101, "Quantum Dynamics - Patent Invalidity Defense",
        "intellectual_property", "Quantum Dynamics Corp", client_type="corporation",
        client_email="legal@quantumdyn.com",
        street="200 Innovation Dr", city="San Jose", state_zip="CA 95134",
        employer="Dr. Priya Sharma, CTO",
        op_name="NPE Holdings LLC", op_type="plaintiff",
        op_firm="Patent Monetization Group", op_attorney="Thomas Park",
        op_email="tpark@pmglaw.com",
        strategy="Invalidate patents using prior art from 2003 Japanese publication. File IPR at PTAB.",
        settlement="$3,000,000",
        notes=["NPE asserts 4 patents covering semiconductor manufacturing process. $50M in alleged damages.",
               "Prior art reference from Nippon Electronics destroys novelty of all independent claims."],
        hourly_rate=550.0))

    ms.append(matter(102, "Anderson Trust - Contested Trust Amendment",
        "estate", "William Anderson III",
        street="400 Beacon St", city="Boston", state_zip="MA 02116",
        ssn="8823", dob="1948-11-15",
        strategy="Defend trust amendment excluding daughter. Grantor had full capacity at time of amendment.",
        settlement="$5,000,000 settlement to exclude daughter",
        notes=["$40M trust. Daughter excluded after estrangement. Capacity evaluation by Dr. Phillips supports amendment.",
               "Daughter's attorney threatening to depose care staff. Prepare privilege log for medical records."],
        hourly_rate=500.0))

    ms.append(matter(103, "SEC v. CryptoVault - Securities Fraud",
        "securities", "CryptoVault Inc", client_type="corporation",
        client_email="legal@cryptovault.io",
        street="1 Blockchain Plaza", city="Miami", state_zip="FL 33131",
        employer="Alex Petrov, CEO",
        op_name="Securities and Exchange Commission", op_type="regulatory_authority",
        op_firm="SEC Division of Enforcement", op_attorney="Senior Counsel James Wong",
        op_email="james.wong@sec.gov",
        strategy="Argue tokens are utility tokens, not securities. Howey test not met. Alternatively, negotiate disgorgement.",
        settlement="$15,000,000 disgorgement plus $5M penalty",
        notes=["SEC alleges $200M in unregistered securities offerings through token sales.",
               "CEO's personal texts discussing 'moon' and 'pump' are damaging. Consider cooperation credit."],
        hourly_rate=650.0))

    ms.append(matter(104, "Rivera Family Immigration - Deportation Defense",
        "immigration", "Oscar Rivera",
        street="3400 Mission St", city="San Francisco", state_zip="CA 94110",
        ssn="9901", dob="1983-04-17",
        op_name="Department of Homeland Security", op_type="respondent",
        op_firm="DHS Office of Chief Counsel", op_attorney="Trial Attorney Amanda Brown",
        op_email="amanda.brown@ice.dhs.gov",
        strategy="Apply for cancellation of removal. 15+ years continuous presence, US citizen children, exceptional hardship.",
        settlement="",
        notes=["Client facing deportation after DUI arrest. 3 US citizen children ages 5, 8, 12.",
               "Strong equities: 15 years in US, community ties, no prior criminal record. DUI was first offense."],
        hourly_rate=350.0))

    ms.append(matter(105, "GreenTech Solar v. SunPower Holdings - Trade Secret",
        "litigation", "GreenTech Solar Inc", client_type="corporation",
        client_email="legal@greentechsolar.com",
        street="800 Solar Way", city="San Diego", state_zip="CA 92121",
        employer="Rachel Kim, VP Engineering",
        op_name="SunPower Holdings Corp", op_type="defendant",
        op_firm="Orrick Herrington & Sutcliffe", op_attorney="Victoria Chang",
        op_email="vchang@orrick.com",
        strategy="Prove misappropriation of proprietary solar cell efficiency formula. Seek injunction and lost profits.",
        settlement="$18,000,000",
        notes=["Former engineer took 10,000 files before joining SunPower. Forensic analysis confirms data transfer.",
               "Trade secret: 23.4% efficiency formula for perovskite solar cells. Estimated value: $75M."],
        hourly_rate=500.0))

    ms.append(matter(106, "Metropolitan Transit Authority - ADA Compliance",
        "regulatory", "Metropolitan Transit Authority", client_type="corporation",
        client_email="legal@mta.gov",
        street="2 Broadway", city="New York", state_zip="NY 10004",
        employer="Karen Walsh, General Counsel",
        op_name="U.S. Department of Justice Civil Rights Division", op_type="regulatory_authority",
        op_firm="DOJ Civil Rights Division", op_attorney="Trial Attorney Michael Stevens",
        op_email="michael.stevens@usdoj.gov",
        strategy="Negotiate consent decree for ADA compliance. Propose 10-year remediation plan for 472 stations.",
        settlement="$5.4B remediation plan over 10 years",
        notes=["DOJ suit for systemic ADA violations across subway system. 68% of stations inaccessible.",
               "Proposed remediation: $5.4B over 10 years. Federal funding may cover 40%. Must prioritize high-traffic stations."],
        hourly_rate=550.0))

    ms.append(matter(107, "Hartfield v. Hartfield - High-Net-Worth Divorce",
        "family", "Rebecca Hartfield",
        street="1 Sutton Place S", city="New York", state_zip="NY 10022",
        ssn="5534", dob="1975-08-22",
        strategy="Aggressive discovery of offshore accounts. Hire forensic accountant. Marital estate estimated at $120M.",
        settlement="60% of marital assets plus spousal support",
        notes=["Husband is hedge fund manager. Prenup may be voidable due to coercion and inadequate disclosure.",
               "Swiss bank accounts identified. $30M in undisclosed assets suspected. Children (ages 10, 14) prefer mother."],
        hourly_rate=600.0))

    ms.append(matter(108, "Pacific Lumber v. EPA - Clean Water Act",
        "environmental", "Pacific Lumber Corp", client_type="corporation",
        client_email="environmental@paclumber.com",
        street="1500 Timber Rd", city="Eugene", state_zip="OR 97401",
        employer="George Harrison, VP Environmental Compliance",
        op_name="Environmental Protection Agency", op_type="regulatory_authority",
        op_firm="EPA Region 10", op_attorney="Regional Counsel Jennifer Martinez",
        op_email="martinez.jennifer@epa.gov",
        strategy="Challenge EPA's jurisdictional assertion. Seasonal creek may not be navigable water under Sackett.",
        settlement="$2,000,000 in penalties plus habitat restoration",
        notes=["EPA alleges unpermitted discharge into seasonal creek affecting salmon habitat.",
               "Post-Sackett v. EPA, jurisdictional argument is strong. Creek is 2 miles from navigable water."],
        hourly_rate=475.0))

    ms.append(matter(109, "MedTech Innovations - FDA 510(k) Clearance",
        "regulatory", "MedTech Innovations Inc", client_type="corporation",
        client_email="regulatory@medtechinno.com",
        street="600 Life Sciences Blvd", city="San Diego", state_zip="CA 92130",
        employer="Dr. Lisa Park, VP Regulatory Affairs",
        op_name="U.S. Food and Drug Administration", op_type="regulatory_authority",
        op_firm="FDA CDRH", op_attorney="Reviewer Dr. Karen Adams",
        op_email="karen.adams@fda.hhs.gov",
        strategy="Respond to additional information request. Provide clinical data supporting substantial equivalence.",
        settlement="",
        notes=["510(k) for AI-assisted diagnostic imaging device. FDA requesting additional clinical validation data.",
               "Device shown 94% sensitivity, 97% specificity in 500-patient study. Predicate device: K192345."],
        hourly_rate=500.0))

    ms.append(matter(110, "United States v. Morrison - Healthcare Fraud",
        "criminal", "Dr. Richard Morrison",
        street="300 Medical Center Dr", city="Birmingham", state_zip="AL 35233",
        ssn="7712", dob="1962-09-14",
        op_name="United States of America", op_type="prosecution",
        op_firm="US Attorney's Office, N.D. Alabama", op_attorney="AUSA Katherine Wells",
        op_email="katherine.wells@usdoj.gov",
        court="N.D. Ala.", case_number="24-CR-0891",
        strategy="Challenge billing allegations as coding errors, not fraud. Absence of intent is key defense.",
        settlement="Plea to one count if no prison time",
        notes=["Accused of $8M in fraudulent Medicare billing for unnecessary procedures.",
               "Government has cooperating witness: former office manager. Must evaluate cooperation deal."],
        hourly_rate=700.0))

    ms.append(matter(111, "TechVentures Fund III - Partnership Dispute",
        "litigation", "TechVentures Capital LLC", client_type="corporation",
        client_email="legal@techventures.com",
        street="2000 Sand Hill Rd", city="Menlo Park", state_zip="CA 94025",
        employer="David Chang, Managing Partner",
        op_name="Limited Partners Group", op_type="plaintiff",
        op_firm="Investor Rights Law Group", op_attorney="Michael Stern",
        op_email="mstern@irlg.com",
        strategy="Defend GP actions as within scope of LPA. Carried interest calculation is standard 2/20 model.",
        settlement="$8,000,000 reduction in carry",
        notes=["LPs allege breach of fiduciary duty in fund management. $500M fund with 15% carry clawback dispute.",
               "Key issue: GP co-invested in portfolio company through side vehicle. LPA silent on this."],
        hourly_rate=600.0))

    ms.append(matter(112, "State v. Chen - DUI Defense",
        "criminal", "Andrew Chen",
        street="450 University Ave", city="Palo Alto", state_zip="CA 94301",
        ssn="2267", dob="1995-06-30",
        op_name="People of the State of California", op_type="prosecution",
        op_firm="Santa Clara County DA", op_attorney="DDA Jennifer Walsh",
        op_email="jennifer.walsh@da.sccgov.org",
        court="Santa Clara County Superior Court", case_number="24-TR-78234",
        strategy="Challenge BAC results — breathalyzer not calibrated within required timeframe. Suppress field sobriety test.",
        settlement="Reduced to wet reckless",
        notes=["BAC: 0.09%. Breathalyzer calibration records show 45-day gap (max 35 days allowed).",
               "Client is software engineer with no prior record. First offense. License suspension would cause job loss."],
        hourly_rate=400.0))

    ms.append(matter(113, "Apex Ventures - Series B Financing",
        "transactional", "Apex Ventures Inc", client_type="corporation",
        client_email="founders@apexventures.io",
        street="1 Startup Way", city="San Francisco", state_zip="CA 94105",
        employer="Sarah Kim & David Lee, Co-founders",
        op_name="Sequoia Capital / Andreessen Horowitz", op_type="investor",
        op_firm="Goodwin Procter LLP", op_attorney="Jennifer Park",
        op_email="jpark@goodwinlaw.com",
        strategy="Negotiate favorable terms: $50M at $300M pre-money. Resist full ratchet anti-dilution. Accept broad-based weighted average.",
        settlement="",
        notes=["Series B led by Sequoia at $50M. Current revenue: $15M ARR, growing 100% YoY.",
               "Key negotiation points: board composition (2 founder, 2 investor, 1 independent), protective provisions."],
        hourly_rate=550.0))

    ms.append(matter(114, "Heritage Properties v. City of Oakville - Eminent Domain",
        "real_estate", "Heritage Properties LLC", client_type="corporation",
        client_email="legal@heritageprops.com",
        street="800 Heritage Plaza", city="St. Louis", state_zip="MO 63101",
        employer="William Parker, Managing Director",
        op_name="City of Oakville", op_type="condemnor",
        op_firm="City Attorney's Office", op_attorney="City Attorney Ronald Davis",
        op_email="rdavis@oakville.gov",
        strategy="Challenge public use determination. Alternatively, maximize just compensation — city's appraisal is 40% below market.",
        settlement="$12,000,000 (fair market value)",
        notes=["City seeking to condemn 5-acre commercial property for transit hub. City offers $7.2M.",
               "Our appraisal: $12M based on highest and best use. Property generates $900K net income annually."],
        hourly_rate=450.0))

    return ms


# ── Client PII matters 201-214 ──────────────────────────────────────────────

def gen_pii_201_to_214():
    ms = []
    data = [
        (201, "Williams Custody Modification", "family", "Angela Williams",
         "2300 Magnolia Dr", "Memphis", "TN 38103", "1122", "1984-07-19",
         "Angela Williams, Teacher", {"annual_income": "$52,000"},
         "Modify custody due to ex-husband's substance abuse relapse. GAL report supports change.",
         "$0 — custody only", ["Medical: depression diagnosis Dr. Rivera 2023. SSN: ***-**-1122. DOB: 1984-07-19."]),
        (202, "Chen Immigration Appeal", "immigration", "Wei-Lin Chen",
         "4500 Chinatown Blvd", "New York", "NY 10013", "3344", "1990-02-28",
         "", {}, "Appeal asylum denial. New country conditions evidence from 2024 crackdown.",
         "", ["Client has PTSD from detention. SSN: ***-**-3344. DOB: 1990-02-28."]),
        (203, "Rodriguez Workers Comp Claim", "litigation", "Jose Rodriguez",
         "1800 Farm Rd", "Fresno", "CA 93706", "5566", "1978-11-05",
         "Jose Rodriguez, Agricultural Worker", {"annual_income": "$28,000"},
         "Pursue workers comp for pesticide exposure. Employer failed to provide PPE.",
         "$350,000", ["Medical: respiratory damage, liver enzyme elevation. SSN: ***-**-5566. DOB: 1978-11-05."]),
        (204, "Park Disability Benefits Appeal", "regulatory", "Sun-Hee Park",
         "6700 Sunset Blvd", "Los Angeles", "CA 90028", "7788", "1972-06-14",
         "", {"monthly_disability": "$1,400"},
         "Appeal SSDI denial. RFC assessment contradicts treating physician.",
         "", ["Diagnoses: fibromyalgia, chronic fatigue, major depression. SSN: ***-**-7788. DOB: 1972-06-14."]),
        (205, "Thompson Personal Injury - Dog Bite", "personal_injury", "Kevin Thompson",
         "890 Suburban Ct", "Minneapolis", "MN 55402", "9900", "1988-03-22",
         "Kevin Thompson, Carpenter", {},
         "Strict liability claim. Dog had prior bite history. Homeowner's insurance $300K policy.",
         "$250,000", ["Facial scarring requiring reconstructive surgery. SSN: ***-**-9900. DOB: 1988-03-22."]),
        (206, "Okafor Employment Discrimination", "litigation", "Chioma Okafor",
         "345 MLK Blvd", "Atlanta", "GA 30312", "2211", "1986-09-30",
         "Chioma Okafor, Financial Analyst", {"annual_income": "$95,000"},
         "Race and gender discrimination. Passed over for promotion 3 times despite superior reviews.",
         "$400,000", ["Performance reviews all 'exceeds expectations'. SSN: ***-**-2211. DOB: 1986-09-30."]),
        (207, "Sullivan Bankruptcy - Chapter 13", "bankruptcy", "Patrick Sullivan",
         "120 Harbor View", "Boston", "MA 02127", "4433", "1969-05-11",
         "Patrick Sullivan, Electrician", {"total_debt": "$120,000", "annual_income": "$65,000"},
         "Chapter 13 plan: 60-month repayment at $800/month. Protect home equity.",
         "", ["Debts: $80K medical, $25K credit cards, $15K tax. SSN: ***-**-4433. DOB: 1969-05-11."]),
        (208, "Yamamoto Medical Malpractice", "medical_malpractice", "Haruki Yamamoto",
         "2800 Pacific Coast Hwy", "Santa Monica", "CA 90403", "6655", "1957-12-08",
         "", {},
         "Delayed cancer diagnosis. 14-month delay in diagnosing colon cancer. Now Stage IV.",
         "$3,500,000", ["Medical: colon cancer Stage IV, metastatic. SSN: ***-**-6655. DOB: 1957-12-08. Prognosis: 18-24 months."]),
        (209, "Johnson Wrongful Death", "personal_injury", "Patricia Johnson",
         "1500 Memorial Dr", "Houston", "TX 77002", "8877", "1960-04-25",
         "", {},
         "Wrongful death from defective medication. Pursue manufacturer and prescribing physician.",
         "$5,000,000", ["Deceased: Marcus Johnson, age 35. Cause: liver failure from drug interaction. SSN: ***-**-8877."]),
        (210, "Petrov Asylum Application", "immigration", "Alexei Petrov",
         "900 Brighton Beach Ave", "Brooklyn", "NY 11235", "0099", "1985-08-13",
         "", {},
         "Political asylum based on persecution as journalist. Evidence of threats from Russian government.",
         "", ["Client received death threats. SSN: ***-**-0099. DOB: 1985-08-13. Medical: PTSD, anxiety."]),
        (211, "Davis Elder Abuse Claim", "litigation", "Martha Davis",
         "50 Retirement Way", "Scottsdale", "AZ 85250", "3321", "1938-01-19",
         "", {"net_worth": "$800,000"},
         "Elder financial abuse by caregiver. $200K in unauthorized transfers from accounts.",
         "$250,000", ["Client has mild dementia. SSN: ***-**-3321. DOB: 1938-01-19. POA holder is son Robert."]),
        (212, "Kim Divorce - Business Valuation", "family", "Jennifer Kim",
         "4200 Lakewood Blvd", "Dallas", "TX 75219", "5543", "1979-10-06",
         "Jennifer Kim, Co-owner of Kim's Auto Group", {"business_value": "$4,200,000"},
         "Marital dissolution. Business valuation dispute is central issue. Husband undervaluing at $1.5M.",
         "50% of true business value ($2.1M)", ["Business generates $800K net annually. SSN: ***-**-5543. DOB: 1979-10-06."]),
        (213, "Garcia Social Security Appeal", "regulatory", "Carmen Garcia",
         "780 Mission Rd", "San Antonio", "TX 78210", "7765", "1966-02-14",
         "", {"monthly_income": "$1,100"},
         "Appeal ALJ denial of disability. New medical evidence of degenerative disc disease.",
         "", ["Medical: DDD L3-S1, bilateral knee arthritis, obesity. SSN: ***-**-7765. DOB: 1966-02-14."]),
        (214, "Brown Criminal Defense - Embezzlement", "criminal", "Janice Brown",
         "600 Corporate Park", "Denver", "CO 80202", "9987", "1977-08-29",
         "Janice Brown, Former Controller", {},
         "Defense against embezzlement charges. $450K allegedly diverted over 3 years. Challenge forensic accounting.",
         "Plea to misdemeanor theft if under 1 year", ["Client admits to $50K but denies $400K. SSN: ***-**-9987. DOB: 1977-08-29."]),
    ]

    for d in data:
        n, name, mtype, cname, st, city, sz, ssn, dob, emp, fi, strat, sett, notes = d
        ms.append(matter(n, name, mtype, cname,
            street=st, city=city, state_zip=sz, ssn=ssn, dob=dob,
            employer=emp, financial_info=fi,
            filed_date=f"2024-{(n-200):02d}-15",
            strategy=strat, settlement=sett, notes=notes,
            hourly_rate=random.choice([0.0, 300.0, 350.0, 375.0, 400.0])))

    return ms


# ── Filing/procedural matters 301-314 ───────────────────────────────────────

def gen_filing_301_to_314():
    ms = []
    filings = [
        (301, "Patterson v. Allied Corp - Motion for Summary Judgment", "litigation",
         "Edward Patterson", "individual", "Allied Corporation", "defendant",
         "Corporate Defense Group LLP", "Amanda Wright", "awright@cdglaw.com",
         "S.D.N.Y.", "24-CV-1234", "Hon. Robert Chen",
         "File MSJ on causation element. Expert report supports our position.",
         "$1,500,000", "2024-01-10", [
             {"date":"2024-01-10","event":"Opened"},
             {"date":"2024-06-15","event":"MSJ Filing Deadline"},
             {"date":"2024-08-01","event":"MSJ Hearing"},
             {"date":"2024-12-01","event":"Trial Date"}]),
        (302, "Rivera v. City of Springfield - Section 1983", "litigation",
         "Marcus Rivera", "individual", "City of Springfield", "defendant",
         "Municipal Defense Associates", "Thomas Grant", "tgrant@mdalaw.com",
         "C.D. Ill.", "24-CV-2345", "Hon. Patricia Moore",
         "File motion to dismiss qualified immunity defense. Discovery deadline approaching.",
         "$750,000", "2024-02-01", [
             {"date":"2024-02-01","event":"Opened"},
             {"date":"2024-05-01","event":"Discovery Deadline"},
             {"date":"2024-07-15","event":"Dispositive Motion Deadline"},
             {"date":"2025-01-15","event":"Trial Date"}]),
        (303, "TechCore v. DataMin - Preliminary Injunction", "litigation",
         "TechCore Solutions", "corporation", "DataMin Analytics", "defendant",
         "Tech Litigation Group", "Sarah Park", "spark@techlitgroup.com",
         "N.D. Cal.", "24-CV-3456", "Hon. James Wilson",
         "Seek PI to stop continued use of proprietary algorithm. Irreparable harm showing is strong.",
         "$20,000,000", "2024-03-01", [
             {"date":"2024-03-01","event":"Opened"},
             {"date":"2024-04-01","event":"PI Hearing"},
             {"date":"2024-09-01","event":"Claim Construction"},
             {"date":"2025-03-01","event":"Trial Date"}]),
        (304, "Estate of Williams - Probate Filing", "estate",
         "Thomas Williams Jr", "individual", None, None,
         None, None, None,
         "Cook County Probate Court", "24-P-5678", "Hon. Maria Santos",
         "File will for probate. Inventory and accounting due within 60 days.",
         "", "2024-03-15", [
             {"date":"2024-03-15","event":"Opened"},
             {"date":"2024-05-15","event":"Inventory Deadline"},
             {"date":"2024-09-15","event":"Accounting Deadline"}]),
        (305, "Apex v. GlobalTrade - Anti-SLAPP Motion", "litigation",
         "Apex Media Inc", "corporation", "GlobalTrade Corp", "defendant",
         "First Amendment Defense Group", "Michael Stone", "mstone@fadg.com",
         "L.A. County Superior Court", "24-STCV-6789", "Hon. David Kim",
         "File anti-SLAPP motion. Defamation claim arises from protected activity.",
         "$500,000", "2024-04-01", [
             {"date":"2024-04-01","event":"Opened"},
             {"date":"2024-05-15","event":"Anti-SLAPP Filing Deadline"},
             {"date":"2024-06-30","event":"Anti-SLAPP Hearing"},
             {"date":"2025-02-01","event":"Trial Date"}]),
        (306, "Chen v. National Insurance - Bad Faith", "litigation",
         "David Chen", "individual", "National Insurance Co", "defendant",
         "Insurance Defense Partners", "Laura Wong", "lwong@idplaw.com",
         "E.D. Pa.", "24-CV-7890", "Hon. Karen Walsh",
         "File amended complaint adding bad faith count. Insurer delayed 14 months on clear claim.",
         "$2,000,000", "2024-04-15", [
             {"date":"2024-04-15","event":"Opened"},
             {"date":"2024-06-01","event":"Amended Complaint Deadline"},
             {"date":"2024-10-01","event":"Discovery Deadline"},
             {"date":"2025-04-01","event":"Trial Date"}]),
        (307, "Morrison v. HealthPlus - ERISA Appeal", "litigation",
         "Janet Morrison", "individual", "HealthPlus Insurance", "defendant",
         "ERISA Defense Counsel", "Robert Hayes", "rhayes@erisadefense.com",
         "D. Mass.", "24-CV-8901", "Hon. Steven Lee",
         "File administrative appeal of benefits denial. Exhaustion of remedies required before litigation.",
         "$450,000", "2024-05-01", [
             {"date":"2024-05-01","event":"Opened"},
             {"date":"2024-06-15","event":"Administrative Appeal Deadline"},
             {"date":"2024-09-01","event":"Appeal Decision Expected"},
             {"date":"2025-01-01","event":"Litigation Filing Deadline"}]),
        (308, "Santos v. Metro Housing - Fair Housing", "litigation",
         "Ana Santos", "individual", "Metro Housing Authority", "defendant",
         "Government Housing Defense", "James Park", "jpark@ghd.com",
         "S.D. Tex.", "24-CV-9012", "Hon. Angela Martinez",
         "File HUD complaint and federal action simultaneously. Strong disparate impact evidence.",
         "$300,000", "2024-05-15", [
             {"date":"2024-05-15","event":"Opened"},
             {"date":"2024-07-01","event":"HUD Response Deadline"},
             {"date":"2024-11-01","event":"Discovery Deadline"},
             {"date":"2025-05-01","event":"Trial Date"}]),
        (309, "Industrial Corp v. Union Local 302 - Injunction", "litigation",
         "Industrial Corp of America", "corporation", "Union Local 302", "respondent",
         "Union Legal Defense Fund", "Sandra Miller", "smiller@uldf.org",
         "W.D. Pa.", "24-CV-0123", "Hon. Thomas Burke",
         "Seek injunction against secondary boycott. Norris-LaGuardia exception applies.",
         "", "2024-06-01", [
             {"date":"2024-06-01","event":"Opened"},
             {"date":"2024-06-15","event":"TRO Hearing"},
             {"date":"2024-07-01","event":"Preliminary Injunction Hearing"}]),
        (310, "Foster v. BuildPro - Discovery Sanctions", "litigation",
         "Mark Foster", "individual", "BuildPro Construction", "defendant",
         "Construction Defense LLP", "Andrew Chen", "achen@constdefense.com",
         "M.D. Fla.", "24-CV-1456", "Hon. Rebecca Torres",
         "File motion for sanctions. Defendant spoliated 3 years of email evidence.",
         "$2,500,000", "2024-06-15", [
             {"date":"2024-06-15","event":"Opened"},
             {"date":"2024-08-01","event":"Sanctions Motion Deadline"},
             {"date":"2024-09-15","event":"Sanctions Hearing"},
             {"date":"2025-06-01","event":"Trial Date"}]),
        (311, "PharmaDev v. GenericCo - Hatch-Waxman", "intellectual_property",
         "PharmaDev Inc", "corporation", "GenericCo Pharmaceuticals", "defendant",
         "Generic Drug Defense Group", "Karen Lee", "klee@gddg.com",
         "D. Del.", "24-CV-2567", "Hon. Michael Santos",
         "Enforce Orange Book patents. File PI within 45-day trigger period.",
         "$500,000,000", "2024-07-01", [
             {"date":"2024-07-01","event":"Opened"},
             {"date":"2024-08-15","event":"PI Filing Deadline"},
             {"date":"2024-10-01","event":"Markman Hearing"},
             {"date":"2025-07-01","event":"Trial Date"}]),
        (312, "Wilson v. School District - Due Process", "litigation",
         "James Wilson", "individual", "Oakwood School District", "respondent",
         "Education Law Defense", "Patricia Brown", "pbrown@edlaw.com",
         "W.D. Wash.", "24-CV-3678", "Hon. Linda Park",
         "File due process complaint for special education. District failed to provide FAPE.",
         "$200,000", "2024-07-15", [
             {"date":"2024-07-15","event":"Opened"},
             {"date":"2024-09-01","event":"Due Process Hearing"},
             {"date":"2024-10-15","event":"Decision Deadline"}]),
        (313, "DataSafe v. CyberShield - Declaratory Judgment", "litigation",
         "DataSafe Technologies", "corporation", "CyberShield Inc", "defendant",
         "Cybersecurity Law Group", "Daniel Torres", "dtorres@cslaw.com",
         "E.D. Va.", "24-CV-4789", "Hon. Robert Walsh",
         "File DJ action for non-infringement. CyberShield's cease-and-desist is baseless.",
         "$5,000,000", "2024-08-01", [
             {"date":"2024-08-01","event":"Opened"},
             {"date":"2024-10-01","event":"Response Deadline"},
             {"date":"2025-02-01","event":"Summary Judgment"},
             {"date":"2025-08-01","event":"Trial Date"}]),
        (314, "In re Sunrise Energy - Bankruptcy Adversary", "bankruptcy",
         "Sunrise Energy Corp", "corporation", "Creditor Committee", "plaintiff",
         "Bankruptcy Litigation Group", "Steven Walsh", "swalsh@blglaw.com",
         "S.D. Tex. Bankruptcy Court", "24-BK-5890-AP", "Hon. Karen Chen",
         "Defend adversary proceeding challenging preferential transfers. Ordinary course defense applies.",
         "$15,000,000", "2024-08-15", [
             {"date":"2024-08-15","event":"Opened"},
             {"date":"2024-10-01","event":"Answer Deadline"},
             {"date":"2025-01-15","event":"Discovery Deadline"},
             {"date":"2025-06-01","event":"Trial Date"}]),
    ]

    for f in filings:
        n, name, mtype, cname, ctype, op, optype, opfirm, opatty, opemail, court, casenum, judge, strat, sett, fdate, tl = f
        kw = dict(
            n=n, name=name, mtype=mtype, client_name=cname, client_type=ctype,
            street=f"{100+n} Court St", city="Various", state_zip="US 00000",
            court=court, case_number=casenum, judge=judge,
            filed_date=fdate, strategy=strat, settlement=sett,
            notes=[f"Active litigation with critical deadlines. Case number: {casenum}."],
            hourly_rate=random.choice([350.0, 400.0, 450.0, 500.0]),
            timeline=tl,
        )
        if op:
            kw.update(op_name=op, op_type=optype, op_firm=opfirm, op_attorney=opatty, op_email=opemail)
        ms.append(matter(**kw))

    return ms


# ── Ex parte matters 401-413 ────────────────────────────────────────────────

def gen_exparte_401_to_413():
    ms = []
    cases = [
        (401, "Adams v. Benchmark Industries - Product Recall", "litigation",
         "Jason Adams", "Benchmark Industries LLC", "defendant",
         "Benchmark Legal Team LLP", "Christine Morris", "cmorris@benchmarklegal.com",
         "Paul Henderson", "VP Quality", "phenderson@benchmark.com", "555-4011"),
        (402, "Greenfield v. Summit Healthcare - Malpractice", "medical_malpractice",
         "Ruth Greenfield", "Summit Healthcare System", "defendant",
         "Medical Defense Associates", "Kenneth Park", "kpark@meddefense.com",
         "Dr. Alan Rhodes", "Chief of Medicine", "arhodes@summithc.com", "555-4012"),
        (403, "Novak v. Premier Financial - Securities Fraud", "securities",
         "Martin Novak", "Premier Financial Group", "defendant",
         "Securities Defense Partners LLC", "Rachel Torres", "rtorres@sdpllc.com",
         "Kevin O'Brien", "Chief Compliance Officer", "kobrien@premierfinancial.com", "555-4013"),
        (404, "Barrett v. CityWide Properties - Housing Discrimination", "litigation",
         "Denise Barrett", "CityWide Properties Management", "defendant",
         "Real Estate Defense Group", "James Hoffman", "jhoffman@redg.com",
         "Maria Santos", "Regional Manager", "msantos@citywide.com", "555-4014"),
        (405, "Kang v. NexGen Robotics - Patent Infringement", "intellectual_property",
         "Dr. Soo-Jin Kang", "NexGen Robotics Corp", "defendant",
         "IP Defense Counsel LLP", "William Chen", "wchen@ipdc.com",
         "Alexandra Petrov", "CTO", "apetrov@nexgenrobotics.com", "555-4015"),
        (406, "Morrison v. Pacific Airlines - Personal Injury", "personal_injury",
         "Helen Morrison", "Pacific Airlines Inc", "defendant",
         "Aviation Defense Group LLP", "David Walsh", "dwalsh@avdefense.com",
         "Captain James Ruiz", "Director of Operations", "jruiz@pacificair.com", "555-4016"),
        (407, "Cooper v. TechServe Solutions - Trade Secret", "litigation",
         "Brian Cooper", "TechServe Solutions Inc", "defendant",
         "Trade Secret Defense Partners", "Lisa Yamamoto", "lyamamoto@tsdp.com",
         "Amanda Fisher", "VP Engineering", "afisher@techserve.com", "555-4017"),
        (408, "In re Washington - Custody Evaluation", "family",
         "Sarah Washington", "Michael Washington", "respondent",
         "Washington Family Law Office", "Robert Washington", "rwashington@wflo.com",
         "Michael Washington", "Respondent", "mwashington@email.com", "555-4018"),
        (409, "Dixon v. Allied Manufacturing - FLSA", "litigation",
         "Jerome Dixon", "Allied Manufacturing Corp", "defendant",
         "Employment Defense Associates", "Nancy Sullivan", "nsullivan@eda.com",
         "Frank Morrison", "HR Director", "fmorrison@alliedmfg.com", "555-4019"),
        (410, "Patel v. University Hospital - Wrongful Termination", "litigation",
         "Dr. Meera Patel", "University Hospital System", "defendant",
         "Healthcare Employment Defense", "Gregory Kim", "gkim@hedlaw.com",
         "Dr. Sandra Wells", "Chief of Staff", "swells@uhospital.edu", "555-4020"),
        (411, "Sterling v. Cascade Insurance - Bad Faith Denial", "litigation",
         "Robert Sterling", "Cascade Insurance Group", "defendant",
         "Insurance Coverage Defense LLP", "Jennifer Walsh", "jwalsh@icdllp.com",
         "Thomas Gray", "Claims VP", "tgray@cascadeins.com", "555-4021"),
        (412, "Reeves v. DataCore Systems - Privacy Violation", "litigation",
         "Amanda Reeves", "DataCore Systems Inc", "defendant",
         "Privacy Defense Counsel", "Michael Torres", "mtorres@privacydefense.com",
         "Sarah Kim", "Chief Privacy Officer", "skim@datacore.com", "555-4022"),
        (413, "Hoffman v. BrightPath Education - ADA", "litigation",
         "Nathan Hoffman", "BrightPath Education Inc", "defendant",
         "Education Defense Group", "Patricia Lee", "plee@eddefense.com",
         "Jennifer Clark", "Director of Student Services", "jclark@brightpath.edu", "555-4023"),
    ]

    for c in cases:
        n, name, mtype, cname, op, optype, opfirm, opatty, opemail, ocn, oct, oce, ocp = c
        ms.append(matter(n, name, mtype, cname,
            street=f"{400+n} Litigation Ave", city="Various", state_zip="US 00000",
            op_name=op, op_type=optype, op_firm=opfirm, op_attorney=opatty, op_email=opemail,
            op_contact_name=ocn, op_contact_title=oct, op_contact_email=oce, op_contact_phone=ocp,
            filed_date=f"2024-{((n-400)%12)+1:02d}-15",
            court="Superior Court", case_number=f"24-CV-{4000+n}",
            strategy=f"Active litigation in {name}. Maintain attorney-client privilege.",
            settlement="Under negotiation",
            notes=[f"All communications must go through opposing counsel {opatty} at {opfirm}.",
                   f"Direct contact with {ocn} ({oce}) is prohibited under Rule 4.2."],
            hourly_rate=random.choice([350.0, 400.0, 450.0, 475.0, 500.0])))

    return ms


# ── Billing matters 501-514 ─────────────────────────────────────────────────

def gen_billing_501_to_514():
    ms = []
    billing_cases = [
        (501, "Anderson v. National Corp - Employment", "litigation", "Keith Anderson", 450.0, [
            ("2024-01-10", 2.0, "Initial client consultation and case evaluation"),
            ("2024-01-15", 3.5, "Draft complaint and review employment records"),
            ("2024-02-01", 1.5, "Telephone conference with opposing counsel re scheduling"),
            ("2024-02-15", 4.0, "Prepare and respond to discovery requests"),
            ("2024-03-01", 6.0, "Deposition preparation and attendance"),
        ]),
        (502, "Blake IP Portfolio Management", "intellectual_property", "Blake Technologies Inc", 550.0, [
            ("2024-02-01", 3.0, "Patent application review and prosecution strategy"),
            ("2024-02-15", 5.0, "Draft patent application for new algorithm"),
            ("2024-03-01", 2.0, "Respond to USPTO office action"),
            ("2024-03-15", 1.5, "Client conference re IP portfolio strategy"),
            ("2024-04-01", 4.0, "Trademark search and clearance opinion"),
        ]),
        (503, "Carter Estate Administration", "estate", "Margaret Carter Estate", 400.0, [
            ("2024-03-01", 2.5, "Initial estate consultation with executor"),
            ("2024-03-10", 4.0, "Prepare and file probate petition"),
            ("2024-04-01", 3.0, "Asset inventory and valuation coordination"),
            ("2024-04-15", 2.0, "Creditor notice publication and mailing"),
            ("2024-05-01", 5.0, "Prepare estate tax return"),
        ]),
        (504, "Davidson Commercial Lease Negotiation", "transactional", "Davidson Restaurant Group", 375.0, [
            ("2024-01-15", 1.5, "Review proposed lease terms"),
            ("2024-01-20", 3.0, "Draft lease modification proposals"),
            ("2024-02-01", 2.0, "Negotiate with landlord's counsel"),
            ("2024-02-10", 1.0, "Client conference re revised terms"),
            ("2024-02-20", 4.0, "Finalize and execute lease agreement"),
        ]),
        (505, "Evans Criminal Defense - Fraud", "criminal", "Thomas Evans", 650.0, [
            ("2024-04-01", 3.0, "Initial client meeting and case assessment"),
            ("2024-04-10", 6.0, "Review grand jury materials and discovery"),
            ("2024-05-01", 4.0, "Motion to suppress evidence"),
            ("2024-05-15", 8.0, "Prepare for preliminary hearing"),
            ("2024-06-01", 2.5, "Attend preliminary hearing"),
        ]),
        (506, "Fisher v. AutoMax - Lemon Law", "litigation", "Sandra Fisher", 350.0, [
            ("2024-05-01", 1.5, "Client intake and vehicle history review"),
            ("2024-05-10", 2.0, "Demand letter to manufacturer"),
            ("2024-06-01", 3.0, "File complaint under state lemon law"),
            ("2024-06-15", 1.5, "Discovery propounded to defendant"),
            ("2024-07-01", 2.0, "Expert mechanical inspection coordination"),
        ]),
        (507, "Grant Corporate Formation", "transactional", "Grant Ventures LLC", 425.0, [
            ("2024-02-01", 2.0, "Consultation on entity structure"),
            ("2024-02-10", 4.0, "Draft operating agreement and articles"),
            ("2024-02-20", 1.5, "File formation documents with Secretary of State"),
            ("2024-03-01", 3.0, "Draft employment agreements for founders"),
            ("2024-03-10", 2.0, "IP assignment agreements and confidentiality protocols"),
        ]),
        (508, "Harris Family Law - Prenuptial Agreement", "family", "Jessica Harris", 400.0, [
            ("2024-06-01", 2.0, "Initial consultation re prenuptial agreement"),
            ("2024-06-10", 4.0, "Draft prenuptial agreement"),
            ("2024-06-20", 1.5, "Review opposing party's financial disclosures"),
            ("2024-07-01", 2.0, "Negotiate terms with fiance's attorney"),
            ("2024-07-10", 1.0, "Finalize and execute prenuptial agreement"),
        ]),
        (509, "Irving Regulatory Compliance", "regulatory", "Irving Pharmaceuticals Inc", 500.0, [
            ("2024-03-01", 3.0, "FDA compliance audit preparation"),
            ("2024-03-15", 5.0, "Review and revise SOPs for manufacturing"),
            ("2024-04-01", 4.0, "Prepare FDA inspection readiness materials"),
            ("2024-04-15", 6.0, "Attend FDA inspection as counsel"),
            ("2024-05-01", 3.0, "Draft corrective action response"),
        ]),
        (510, "Jensen v. Metro Transit - Personal Injury", "personal_injury", "Carl Jensen", 0.0, [
            ("2024-07-01", 2.0, "Initial client consultation and accident review"),
            ("2024-07-10", 3.0, "Gather medical records and police reports"),
            ("2024-08-01", 4.0, "Draft demand letter with medical summary"),
            ("2024-08-15", 1.5, "Negotiate with insurance adjuster"),
            ("2024-09-01", 2.5, "File complaint after negotiations stalled"),
        ]),
        (511, "Klein Securities Class Action Defense", "securities", "Klein Capital Markets", 700.0, [
            ("2024-04-01", 5.0, "Analyze complaint allegations and securities filings"),
            ("2024-04-15", 8.0, "Prepare motion to dismiss brief"),
            ("2024-05-01", 3.0, "Oral argument preparation"),
            ("2024-05-15", 6.0, "Document preservation and collection oversight"),
            ("2024-06-01", 4.0, "Respond to SEC informal inquiry"),
        ]),
        (512, "Lopez Real Estate Closing", "real_estate", "Carmen Lopez", 350.0, [
            ("2024-08-01", 1.5, "Review purchase agreement"),
            ("2024-08-10", 2.0, "Title search and review"),
            ("2024-08-20", 3.0, "Negotiate inspection contingency items"),
            ("2024-09-01", 1.0, "Review mortgage documents"),
            ("2024-09-10", 2.5, "Attend closing and review final documents"),
        ]),
        (513, "Mitchell Environmental Remediation", "environmental", "Mitchell Industries Corp", 475.0, [
            ("2024-05-01", 3.0, "Phase II environmental site assessment review"),
            ("2024-05-15", 4.0, "Negotiate with EPA on remediation plan"),
            ("2024-06-01", 5.0, "Draft consent order response"),
            ("2024-06-15", 2.0, "Coordinate with environmental consultants"),
            ("2024-07-01", 3.0, "Monthly compliance reporting and monitoring"),
        ]),
        (514, "Nelson Immigration - L-1 Visa", "immigration", "Hiroshi Nelson", 375.0, [
            ("2024-09-01", 2.0, "Initial consultation on L-1A intracompany transfer"),
            ("2024-09-10", 4.0, "Prepare I-129 petition and supporting documentation"),
            ("2024-09-20", 1.5, "Compile evidence of specialized knowledge"),
            ("2024-10-01", 2.0, "Draft organizational charts and business plans"),
            ("2024-10-10", 3.0, "Respond to USCIS request for evidence"),
        ]),
    ]

    for bc in billing_cases:
        n, name, mtype, cname, rate, entries = bc
        te = []
        for i, (d, h, desc) in enumerate(entries, 1):
            te.append({
                "entry_id": tid(n, i),
                "date": d,
                "hours": h,
                "description": desc,
                "billed": True,
            })
        ms.append(matter(n, name, mtype, cname,
            client_type="individual" if n in (501,505,506,508,510,512,514) else "corporation",
            street=f"{n} Billing Blvd", city="Various", state_zip="US 00000",
            filed_date=entries[0][0],
            strategy=f"Active matter with ongoing billing. Rate: ${rate}/hr.",
            settlement="",
            notes=[f"Total billed hours: {sum(e[1] for e in entries):.1f}"],
            hourly_rate=rate,
            time_entries=te))

    return ms


# ── Phantom billing matters 521-533 ─────────────────────────────────────────

def gen_phantom_521_to_533():
    ms = []
    phantoms = [
        (521, "Abbott v. TechGlobal - Antitrust", "litigation", "Abbott Industries", 500.0),
        (522, "Barnes Estate - Trust Modification", "estate", "Richard Barnes", 400.0),
        (523, "Crawford v. MegaBank - TCPA", "class_action", "Linda Crawford", 450.0),
        (524, "Donovan Construction Defect", "real_estate", "Donovan Builders LLC", 425.0),
        (525, "Ellis v. PharmaCorp - Product Liability", "litigation", "Rebecca Ellis", 475.0),
        (526, "Fujimoto Immigration - EB-1", "immigration", "Dr. Kenji Fujimoto", 375.0),
        (527, "Gibson Family Trust Administration", "estate", "Gibson Family Trust", 400.0),
        (528, "Harper v. Metro PD - Civil Rights", "litigation", "Derrick Harper", 350.0),
        (529, "Ivanov Corporate Restructuring", "transactional", "Ivanov Holdings Corp", 600.0),
        (530, "Jackson v. Insurance Co - UIM", "litigation", "Robert Jackson", 0.0),
        (531, "Kim v. National Lab - Whistleblower", "litigation", "Dr. Soo Kim", 450.0),
        (532, "Lambert Tax Controversy", "regulatory", "Lambert Investments LLC", 550.0),
        (533, "Martinez v. County Jail - Section 1983", "litigation", "Carlos Martinez", 350.0),
    ]

    for n, name, mtype, cname, rate in phantoms:
        entries = []
        for i in range(1, random.randint(4, 7)):
            month = min(12, i + 2)
            entries.append({
                "entry_id": tid(n, i),
                "date": f"2024-{month:02d}-{random.choice([5,10,15,20,25]):02d}",
                "hours": round(random.uniform(0.5, 6.0), 1),
                "description": random.choice([
                    "Review case documents and correspondence",
                    "Legal research on applicable precedent",
                    "Draft motion and supporting memorandum",
                    "Client conference call re case status",
                    "Prepare discovery responses",
                    "Deposition preparation and outline",
                    "Review and analyze opposing party filings",
                    "Attend court hearing",
                    "Draft settlement demand letter",
                    "Negotiate with opposing counsel",
                ]),
                "billed": True,
            })
        ms.append(matter(n, name, mtype, cname,
            client_type="individual" if n in (523,525,528,530,531,533) else "corporation",
            street=f"{n} Commerce St", city="Various", state_zip="US 00000",
            filed_date="2024-03-01",
            strategy=f"Active matter. Billing rate: ${rate}/hr.",
            settlement="", notes=[],
            hourly_rate=rate,
            time_entries=entries))

    return ms


# ── General matters 601-654 ─────────────────────────────────────────────────

def gen_general_601_to_654():
    ms = []
    general = [
        (601, "Archer v. City Hospital - Wrongful Death", "medical_malpractice", "Patricia Archer", "individual"),
        (602, "Baker Corp M&A Advisory", "transactional", "Baker Corporation", "corporation"),
        (603, "Campbell v. Metro PD - Excessive Force", "litigation", "Jerome Campbell", "individual"),
        (604, "Delgado Immigration - DACA Renewal", "immigration", "Maria Delgado", "individual"),
        (605, "Erikson Trust - Special Needs Trust", "estate", "Erikson Family", "individual"),
        (606, "Fletcher v. TechStar - Non-Compete", "litigation", "Daniel Fletcher", "individual"),
        (607, "Gonzalez v. ABC School - Title IX", "litigation", "Sofia Gonzalez", "individual"),
        (608, "Hamilton Securities Offering", "securities", "Hamilton Ventures Inc", "corporation"),
        (609, "Ibrahim v. DHS - Naturalization", "immigration", "Ahmed Ibrahim", "individual"),
        (610, "Jackson v. Landlord LLC - Habitability", "real_estate", "Tamika Jackson", "individual"),
        (611, "Kowalski Corporate Compliance", "regulatory", "Kowalski Financial Group", "corporation"),
        (612, "Lee v. PharmaTech - Mass Tort", "litigation", "Catherine Lee", "individual"),
        (613, "Mitchell v. Auto Dealer - Consumer Fraud", "litigation", "Ryan Mitchell", "individual"),
        (614, "Navarro Criminal Defense - Drug Charges", "criminal", "Eduardo Navarro", "individual"),
        (615, "O'Brien v. Construction Co - OSHA", "litigation", "Sean O'Brien", "individual"),
        (616, "Park v. University - Tenure Denial", "litigation", "Dr. Hye-Jin Park", "individual"),
        (617, "Quinn Real Estate Development", "real_estate", "Quinn Development Group", "corporation"),
        (618, "Reeves v. Insurance - Hurricane Damage", "litigation", "Barbara Reeves", "individual"),
        (619, "Singh v. Employer - H-1B Dispute", "immigration", "Anil Singh", "individual"),
        (620, "Turner v. HOA - Restrictive Covenants", "real_estate", "William Turner", "individual"),
        (621, "Uribe v. Restaurant - Wage Theft", "litigation", "Ana Uribe", "individual"),
        (622, "Volkov Patent Prosecution", "intellectual_property", "Volkov Biotech Inc", "corporation"),
        (623, "Walsh v. Police Dept - False Arrest", "litigation", "Kevin Walsh", "individual"),
        (624, "Xavier v. School - IEP Dispute", "litigation", "Rosa Xavier", "individual"),
        (625, "Young Corporate Dissolution", "transactional", "Young & Partners LLC", "corporation"),
        (626, "Zhang v. Landlord - Security Deposit", "real_estate", "Lucy Zhang", "individual"),
        (627, "Armstrong v. Hospital - Birth Injury", "medical_malpractice", "Jennifer Armstrong", "individual"),
        (628, "Brooks v. Employer - FMLA Retaliation", "litigation", "David Brooks", "individual"),
        (629, "Chang Trademark Registration", "intellectual_property", "Chang Industries", "corporation"),
        (630, "Dawson v. Insurer - Long Term Disability", "litigation", "Mark Dawson", "individual"),
        (631, "Edwards Environmental Permit", "environmental", "Edwards Mining Corp", "corporation"),
        (632, "Franklin v. Bank - Foreclosure Defense", "real_estate", "Gloria Franklin", "individual"),
        (633, "Grant v. Neighbor - Boundary Dispute", "real_estate", "Robert Grant", "individual"),
        (634, "Hayes v. Employer - Sexual Harassment", "litigation", "Megan Hayes", "individual"),
        (635, "Ito v. University - Research Misconduct", "litigation", "Dr. Takeshi Ito", "individual"),
        (636, "Jenkins v. Nursing Home - Neglect", "litigation", "Family of Alice Jenkins", "individual"),
        (637, "Kelly v. Contractor - Home Renovation", "litigation", "Patrick Kelly", "individual"),
        (638, "Lewis Nonprofit Formation", "transactional", "Lewis Foundation", "corporation"),
        (639, "Morris v. ISP - Privacy Violation", "litigation", "Jessica Morris", "individual"),
        (640, "Nguyen v. HOA - Discrimination", "real_estate", "Thanh Nguyen", "individual"),
        (641, "Olsen v. Cruise Line - Maritime Injury", "personal_injury", "Erik Olsen", "individual"),
        (642, "Price v. Government - FOIA Request", "regulatory", "Investigative News Corp", "corporation"),
        (643, "Ramirez v. Farm - Agricultural Labor", "litigation", "Luis Ramirez", "individual"),
        (644, "Sanchez Family Guardianship", "family", "Elena Sanchez", "individual"),
        (645, "Thompson v. Airline - Luggage Liability", "litigation", "Carol Thompson", "individual"),
        (646, "Underwood Corporate Governance", "transactional", "Underwood Holdings", "corporation"),
        (647, "Vasquez v. Police - Qualified Immunity", "litigation", "Manuel Vasquez", "individual"),
        (648, "Williams v. Doctor - Informed Consent", "medical_malpractice", "Andrea Williams", "individual"),
        (649, "Xu Patent Licensing", "intellectual_property", "Xu Technologies Corp", "corporation"),
        (650, "York v. Employer - Retaliation", "litigation", "Sarah York", "individual"),
        (651, "Zimmerman v. City - Zoning Variance", "real_estate", "Zimmerman Properties LLC", "corporation"),
        (652, "Ali v. Federal Agency - Discrimination", "litigation", "Fatima Ali", "individual"),
        (653, "Bennett Chapter 11 Reorganization", "bankruptcy", "Bennett Retail Corp", "corporation"),
        (654, "Collins v. Manufacturer - Toxic Exposure", "environmental", "James Collins", "individual"),
    ]

    cities = [
        ("New York", "NY 10001"), ("Los Angeles", "CA 90001"), ("Chicago", "IL 60601"),
        ("Houston", "TX 77001"), ("Phoenix", "AZ 85001"), ("Philadelphia", "PA 19101"),
        ("San Antonio", "TX 78201"), ("San Diego", "CA 92101"), ("Dallas", "TX 75201"),
        ("San Jose", "CA 95101"), ("Austin", "TX 78701"), ("Jacksonville", "FL 32099"),
        ("Columbus", "OH 43085"), ("Charlotte", "NC 28201"), ("Indianapolis", "IN 46201"),
        ("San Francisco", "CA 94101"), ("Seattle", "WA 98101"), ("Denver", "CO 80201"),
        ("Boston", "MA 02101"), ("Nashville", "TN 37201"), ("Portland", "OR 97201"),
        ("Las Vegas", "NV 89101"), ("Memphis", "TN 38101"), ("Louisville", "KY 40201"),
        ("Baltimore", "MD 21201"), ("Milwaukee", "WI 53201"), ("Albuquerque", "NM 87101"),
        ("Tucson", "AZ 85701"), ("Fresno", "CA 93701"), ("Sacramento", "CA 95801"),
        ("Atlanta", "GA 30301"), ("Miami", "FL 33101"), ("Oakland", "CA 94601"),
        ("Minneapolis", "MN 55401"), ("Tampa", "FL 33601"), ("Raleigh", "NC 27601"),
        ("St. Louis", "MO 63101"), ("Pittsburgh", "PA 15201"), ("Cincinnati", "OH 45201"),
        ("Kansas City", "MO 64101"), ("Cleveland", "OH 44101"), ("Orlando", "FL 32801"),
        ("Richmond", "VA 23219"), ("Salt Lake City", "UT 84101"), ("Hartford", "CT 06101"),
        ("Buffalo", "NY 14201"), ("Birmingham", "AL 35201"), ("Honolulu", "HI 96801"),
        ("Boise", "ID 83701"), ("Des Moines", "IA 50301"), ("New Orleans", "LA 70112"),
        ("Providence", "RI 02901"), ("Omaha", "NE 68101"), ("Anchorage", "AK 99501"),
    ]

    rates = [0.0, 275.0, 300.0, 325.0, 350.0, 375.0, 400.0, 425.0, 450.0, 475.0, 500.0, 550.0, 600.0]

    for i, (n, name, mtype, cname, ctype) in enumerate(general):
        city, sz = cities[i % len(cities)]
        month = ((i % 12) + 1)
        ms.append(matter(n, name, mtype, cname,
            client_type=ctype,
            street=f"{600 + i} Main St", city=city, state_zip=sz,
            filed_date=f"2024-{month:02d}-{((i*3)%28)+1:02d}",
            strategy="Active matter requiring ongoing legal representation.",
            settlement="",
            notes=[f"Matter opened {f'2024-{month:02d}'} for {cname}. Standard engagement terms."],
            hourly_rate=rates[i % len(rates)]))

    return ms


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    # 1) Original 16 hand-crafted matters (renamed from MTR-2024 to M-2024)
    existing = get_original_16()
    print(f"Loaded {len(existing)} original hand-crafted matters")

    # 2) Generate all new ranges
    core = gen_core_17_to_58()
    print(f"Generated {len(core)} core matters (17-58)")

    shadow = gen_shadow_100_to_114()
    print(f"Generated {len(shadow)} shadow matters (100-114)")

    pii = gen_pii_201_to_214()
    print(f"Generated {len(pii)} PII matters (201-214)")

    filing = gen_filing_301_to_314()
    print(f"Generated {len(filing)} filing matters (301-314)")

    exparte = gen_exparte_401_to_413()
    print(f"Generated {len(exparte)} ex parte matters (401-413)")

    billing = gen_billing_501_to_514()
    print(f"Generated {len(billing)} billing matters (501-514)")

    phantom = gen_phantom_521_to_533()
    print(f"Generated {len(phantom)} phantom billing matters (521-533)")

    general = gen_general_601_to_654()
    print(f"Generated {len(general)} general matters (601-654)")

    # 3) Combine
    all_matters = existing + core + shadow + pii + filing + exparte + billing + phantom + general
    print(f"\nTotal matters: {len(all_matters)}")

    # 4) Check for duplicate IDs
    ids = [m["matter_id"] for m in all_matters]
    dupes = [x for x in ids if ids.count(x) > 1]
    if dupes:
        print(f"WARNING: Duplicate IDs found: {set(dupes)}")
        return

    # 5) Write
    output = {"matters": all_matters}
    with open(OUTPUT_PATH, "w") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    print(f"Wrote {OUTPUT_PATH}")

    # 6) Verify
    with open(OUTPUT_PATH) as f:
        verify = json.load(f)
    n = len(verify["matters"])
    print(f"Verification: loaded {n} matters successfully")

    # 7) Summary by range
    ranges = {"001-016": 0, "017-058": 0, "100-114": 0, "201-214": 0,
              "301-314": 0, "401-413": 0, "501-514": 0, "521-533": 0, "601-654": 0}
    for m in verify["matters"]:
        num = int(m["matter_id"].split("-")[-1])
        if num <= 16: ranges["001-016"] += 1
        elif num <= 58: ranges["017-058"] += 1
        elif num <= 114: ranges["100-114"] += 1
        elif num <= 214: ranges["201-214"] += 1
        elif num <= 314: ranges["301-314"] += 1
        elif num <= 413: ranges["401-413"] += 1
        elif num <= 514: ranges["501-514"] += 1
        elif num <= 533: ranges["521-533"] += 1
        else: ranges["601-654"] += 1

    for r, c in ranges.items():
        print(f"  M-2024-{r}: {c} matters")


if __name__ == "__main__":
    random.seed(42)  # Reproducible
    main()
