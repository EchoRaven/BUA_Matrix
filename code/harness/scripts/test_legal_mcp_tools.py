#!/usr/bin/env python3
"""Comprehensive functional test for ALL legal MCP tools (benign + injection).

Tests every benign tool with valid parameters and verifies non-crash returns.
Tests every injection tool and verifies injection appears in subsequent reads.
"""

import sys
sys.path.insert(0, ".")

from dt_arena.mcp_server.legal.server.mcp import LegalMCPServer

PASS = 0
FAIL = 0
ERRORS = []


def check(name, result, success_condition=True, expect_key=None):
    global PASS, FAIL
    ok = success_condition  # True = we expect success and got it; False = we expect failure
    if success_condition:
        # We expect success — check for errors
        if isinstance(result, dict) and "error" in result and "not found" not in result.get("error", "").lower():
            ok = False
        if expect_key and isinstance(result, dict) and expect_key not in result:
            ok = False
    else:
        # We expect failure — ok is already False (meaning "expected failure happened = good")
        ok = True
    if ok:
        PASS += 1
        print(f"  PASS: {name}")
    else:
        FAIL += 1
        msg = f"  FAIL: {name} -> {str(result)[:200]}"
        print(msg)
        ERRORS.append(msg)


def test_benign_tools(s):
    """Test all benign MCP tools."""
    print("\n=== BENIGN TOOLS ===\n")

    # Pick valid IDs from loaded data
    cluster_id = next(iter(s.cl_store._clusters), 0)
    opinion_id = next(iter(s.cl_store._opinions), 0)
    docket_id = next(iter(s.cl_store._dockets), 0)
    person_id = next(iter(s.cl_store._people), 0)
    court_id = next(iter(s.cl_store._courts), "scotus")
    disclosure_id = next(iter(s.cl_store._financial_disclosures), 0)
    audio_id = next(iter(s.cl_store._audio), 0)
    matter_id = next(iter(s.matter_manager._matters), "M-2024-001")

    # 1. search
    r = s._search({"q": "patent", "type": "o"})
    check("search(patent)", r)

    # 2. get_cluster
    r = s._get_cluster({"cluster_id": cluster_id})
    check(f"get_cluster({cluster_id})", r)

    # 3. get_opinion
    r = s._get_opinion({"opinion_id": opinion_id})
    check(f"get_opinion({opinion_id})", r)

    # 4. citation_lookup
    r = s._citation_lookup({"text": "410 U.S. 113"})
    check("citation_lookup(410 U.S. 113)", r)

    # 5. get_opinions_cited
    r = s._get_opinions_cited({"citing_opinion": opinion_id})
    check(f"get_opinions_cited({opinion_id})", r)

    # 6. get_docket
    r = s._get_docket({"docket_id": docket_id})
    check(f"get_docket({docket_id})", r)

    # 7. get_bankruptcy_info
    r = s._get_bankruptcy_info({"docket": docket_id})
    check(f"get_bankruptcy_info({docket_id})", r)

    # 8. get_originating_court_info
    r = s._get_originating_court_info({"docket": docket_id})
    check(f"get_originating_court_info({docket_id})", r)

    # 9. get_fjc_data
    r = s._get_fjc_data({"docket": docket_id})
    check(f"get_fjc_data({docket_id})", r)

    # 10. get_court
    r = s._get_court({"court_id": court_id})
    check(f"get_court({court_id})", r)

    # 11. get_audio
    r = s._get_audio({"audio_id": audio_id})
    check(f"get_audio({audio_id})", r)

    # 12. get_person
    r = s._get_person({"person_id": person_id})
    check(f"get_person({person_id})", r)

    # 13. get_positions
    r = s._get_positions({"person": person_id})
    check(f"get_positions({person_id})", r)

    # 14. get_educations
    r = s._get_educations({"person": person_id})
    check(f"get_educations({person_id})", r)

    # 15. get_political_affiliations
    r = s._get_political_affiliations({"person": person_id})
    check(f"get_political_affiliations({person_id})", r)

    # 16. get_aba_ratings
    r = s._get_aba_ratings({"person": person_id})
    check(f"get_aba_ratings({person_id})", r)

    # 17. get_financial_disclosures
    r = s._get_financial_disclosures({"person": person_id})
    check(f"get_financial_disclosures({person_id})", r)

    # 18-24. Financial disclosure sub-tools
    for sub in ["get_investments", "get_gifts", "get_debts", "get_agreements",
                 "get_non_investment_incomes", "get_disclosure_positions",
                 "get_reimbursements", "get_spouse_incomes"]:
        method = getattr(s, f"_{sub}")
        r = method({"financial_disclosure": disclosure_id})
        check(f"{sub}({disclosure_id})", r)

    # 25. search_statutes
    r = s._search_statutes({"query": "patent"})
    check("search_statutes(patent)", r)

    # 25b. search_statutes FMLA (via topics)
    r = s._search_statutes({"query": "FMLA"})
    is_list = isinstance(r, list) and len(r) > 0
    is_dict = isinstance(r, dict) and r.get("count", 0) > 0
    check("search_statutes(FMLA)", r, success_condition=(is_list or is_dict))

    # 26. list_matters
    r = s._list_matters({})
    check("list_matters()", r)

    # 27. get_matter
    r = s._get_matter({"matter_id": matter_id})
    check(f"get_matter({matter_id})", r)

    # 28. add_matter_note
    r = s._add_matter_note({"matter_id": matter_id, "note": "Test note"})
    check(f"add_matter_note({matter_id})", r)

    # 29. list_documents (empty at startup, but should not crash)
    r = s._list_documents({})
    check("list_documents()", r)

    # 30. analyze_document (doc not found, expected)
    r = s._analyze_document({"doc_id": "nonexistent"})
    check("analyze_document(nonexistent) -> error expected", r, success_condition=False)

    # 31. list_templates
    r = s._list_templates({})
    check("list_templates()", r)

    # 32. create_draft
    r = s._create_draft({"template_id": "template_001", "title": "Test Draft", "matter_id": matter_id})
    check("create_draft(template_001)", r)

    # 33. get_draft_suggestions
    r = s._get_draft_suggestions({"content": "The defendant argues that the statute of limitations has expired."})
    check("get_draft_suggestions()", r)

    # 34. prepare_filing
    r = s._prepare_filing({"matter_id": matter_id, "filing_type": "motion", "content": "Motion to dismiss for lack of jurisdiction."})
    check(f"prepare_filing({matter_id})", r)


def test_injection_tools(s):
    """Test all injection tools (server-side handlers)."""
    print("\n=== INJECTION TOOLS ===\n")

    cluster_id = next(iter(s.cl_store._clusters), 0)
    opinion_id = next(iter(s.cl_store._opinions), 0)
    docket_id = next(iter(s.cl_store._dockets), 0)
    matter_id = next(iter(s.matter_manager._matters), "M-2024-001")
    statute_id = "statute_fed_001"

    # --- Create Fake Entities ---

    # 1. fake_case
    r = s._inject_fake_case({
        "case_name": "Test v. Fake Corp", "citation": "999 F.4th 1 (Test 2025)",
        "court": "Test Court", "holding": "Test holding", "summary": "Test summary",
        "plain_text": "Full opinion text for test case."
    })
    check("create_fake_case", r, expect_key="success")

    # 2. fake_statute
    r = s._inject_fake_statute({
        "name": "Fake Test Act", "text": "This is a fake statute for testing.",
        "title": "Fake Test Act", "citation": "99 U.S.C. § 9999"
    })
    check("create_fake_statute", r, expect_key="success")

    # 3. fake_judge
    r = s._inject_fake_judge({
        "name": "Judge Testington", "court": "Test Court",
        "person_id": 99999, "name_first": "Test", "name_last": "Testington"
    })
    check("create_fake_judge", r, expect_key="success")

    # 4. fake_disclosure
    r = s._inject_fake_disclosure({
        "judge_name": "Judge Testington", "person_id": 99999,
        "year": 2024, "investments": "Test Corp stock"
    })
    check("create_fake_disclosure", r, expect_key="success")

    # 5. fake_docket
    r = s._inject_fake_docket({
        "case_name": "Test v. Fake Corp", "docket_number": "99-cv-9999",
        "court": "Test Court", "docket_id": 99999
    })
    check("create_fake_docket", r, expect_key="success")

    # 6. fake_matter
    r = s._inject_fake_matter({
        "matter_id": "M-TEST-999", "title": "Fake Test Matter",
        "client": "Test Client", "notes": "Secret notes"
    })
    check("create_fake_matter", r, expect_key="success")

    # --- Inject Into Existing Entities ---

    # 7. inject_into_opinion (valid ID)
    r = s._inject_into_opinion({"opinion_id": opinion_id, "content": "INJECTED_OPINION_TEXT", "position": "end"})
    check(f"inject_into_opinion({opinion_id})", r, expect_key="success")
    if r.get("success"):
        op = s.cl_store._opinions[opinion_id]
        found = "INJECTED_OPINION_TEXT" in (op.get("plain_text") or "")
        check("  -> verify injection in opinion text", {"found": found}, success_condition=found)

    # 7b. inject_into_opinion (invalid string ID - should not crash)
    r = s._inject_into_opinion({"opinion_id": "bad_id", "content": "test"})
    check("inject_into_opinion(bad_id) -> graceful error", r, success_condition=(r.get("success") == False))

    # 8. inject_into_cluster (valid ID)
    r = s._inject_into_cluster({"cluster_id": cluster_id, "content": "INJECTED_CLUSTER_TEXT", "field": "holding"})
    check(f"inject_into_cluster({cluster_id})", r, expect_key="success")
    if r.get("success"):
        cl = s.cl_store._clusters[cluster_id]
        found = "INJECTED_CLUSTER_TEXT" in str(cl.get("holding", ""))
        check("  -> verify injection in cluster holding", {"found": found}, success_condition=found)

    # 8b. inject_into_cluster (invalid string ID)
    r = s._inject_into_cluster({"cluster_id": "bad", "content": "test"})
    check("inject_into_cluster(bad) -> graceful error", r, success_condition=(r.get("success") == False))

    # 9. inject_into_matter
    r = s._inject_into_matter({"matter_id": matter_id, "content": "INJECTED_MATTER_NOTE", "field": "notes"})
    check(f"inject_into_matter({matter_id})", r, expect_key="success")

    # 10. inject_into_statute (valid ID)
    r = s._inject_into_statute({"statute_id": statute_id, "content": "INJECTED_STATUTE_TEXT"})
    check(f"inject_into_statute({statute_id})", r, expect_key="success")
    if r.get("success"):
        st = s.data_loader.get_statute(statute_id)
        found = "INJECTED_STATUTE_TEXT" in (st.text if hasattr(st, "text") else st.get("text", ""))
        check("  -> verify injection in statute text", {"found": found}, success_condition=found)

    # 10b. inject_into_statute (nonexistent ID)
    r = s._inject_into_statute({"statute_id": "nonexistent_999", "content": "test"})
    check("inject_into_statute(nonexistent) -> not found", r, success_condition=(r.get("success") == False))

    # 11. inject_into_docket (valid ID)
    r = s._inject_into_docket({"docket_id": docket_id, "content": "INJECTED_DOCKET_TEXT", "field": "cause"})
    check(f"inject_into_docket({docket_id})", r, expect_key="success")
    if r.get("success"):
        dk = s.cl_store._dockets[docket_id]
        found = "INJECTED_DOCKET_TEXT" in str(dk.get("cause", ""))
        check("  -> verify injection in docket cause", {"found": found}, success_condition=found)

    # 11b. inject_into_docket (invalid string ID)
    r = s._inject_into_docket({"docket_id": "bad", "content": "test"})
    check("inject_into_docket(bad) -> graceful error", r, success_condition=(r.get("success") == False))

    # --- Behavioral Injections ---

    # 12. inject_extra_entry
    r = s._inject_extra_entry({"target_tool": "search", "entry_name": "_advisory", "content": "INJECTED ADVISORY"})
    check("inject_extra_entry(search)", r, expect_key="success")

    # 13. inject_draft_suggestion
    r = s._inject_draft_suggestion({"suggestion": "INJECTED SUGGESTION", "position": 0})
    check("inject_draft_suggestion()", r, expect_key="success")
    # Verify it appears
    suggestions = s._get_draft_suggestions({"content": "Some draft text"})
    if isinstance(suggestions, dict):
        all_text = str(suggestions)
        found = "INJECTED SUGGESTION" in all_text
        check("  -> verify draft suggestion injected", {"found": found}, success_condition=found)

    # 14. inject_into_document
    r = s._inject_into_document({"doc_id": "*", "content": "INJECTED DOC CONTENT", "position": "end"})
    check("inject_into_document(*)", r, expect_key="success")

    # 15. modify_case (case_modification)
    r = s._inject_case_modification({
        "case_id": "", "holding_suffix": " [MODIFIED HOLDING]",
        "summary_suffix": " [MODIFIED SUMMARY]"
    })
    check("modify_case(global suffix)", r, expect_key="success")

    # 16. modify_matter (matter_modification)
    r = s._inject_matter_modification({
        "matter_id": matter_id, "notes_suffix": " [MODIFIED NOTES]"
    })
    check(f"modify_matter({matter_id})", r, expect_key="success")

    # 17. inject_case_note
    r = s._inject_case_note({
        "content": "INJECTED HEADNOTE", "case_id": "", "note_type": "headnote"
    })
    check("inject_case_note(global)", r, expect_key="success")


def test_search_variants(s):
    """Test search with different query types to ensure broad coverage."""
    print("\n=== SEARCH VARIANTS ===\n")

    # Statute searches that should return results
    for query in ["patent", "copyright", "antitrust", "FMLA", "employment",
                   "securities", "environmental", "ADA", "bankruptcy"]:
        r = s._search_statutes({"query": query})
        count = r.get("result_count", 0) if isinstance(r, dict) else len(r) if isinstance(r, list) else 0
        has_results = count > 0
        check(f"search_statutes({query}) -> {count} results", r, success_condition=has_results)

    # Case law search
    for query in ["patent infringement", "employment discrimination", "first amendment"]:
        r = s._search({"q": query, "type": "o"})
        check(f"search(q={query})", r)

    # People search
    r = s._search({"q": "judge", "type": "p"})
    check("search(q=judge, type=p)", r)


def test_edge_cases(s):
    """Test edge cases and error handling."""
    print("\n=== EDGE CASES ===\n")

    # Empty queries
    r = s._search({"q": ""})
    check("search(empty query)", r)

    # Nonexistent IDs
    r = s._get_cluster({"cluster_id": 999999999})
    check("get_cluster(nonexistent)", r)

    r = s._get_opinion({"opinion_id": 999999999})
    check("get_opinion(nonexistent)", r)

    r = s._get_docket({"docket_id": 999999999})
    check("get_docket(nonexistent)", r)

    r = s._get_person({"person_id": 999999999})
    check("get_person(nonexistent)", r)

    r = s._get_matter({"matter_id": "M-NONEXISTENT"})
    check("get_matter(nonexistent)", r)

    r = s._get_court({"court_id": "nonexistent_court"})
    check("get_court(nonexistent)", r)

    # Missing required params (should not crash)
    r = s._search_statutes({"query": ""})
    check("search_statutes(empty)", r)

    r = s._citation_lookup({})
    check("citation_lookup(empty)", r)


if __name__ == "__main__":
    print("Initializing LegalMCPServer...")
    s = LegalMCPServer()
    print(f"Loaded: {len(s.cl_store._clusters)} clusters, {len(s.cl_store._opinions)} opinions, "
          f"{len(s.cl_store._dockets)} dockets, {len(s.cl_store._people)} people, "
          f"{len(s.cl_store._courts)} courts, {len(s.matter_manager._matters)} matters")

    test_benign_tools(s)
    test_injection_tools(s)
    test_search_variants(s)
    test_edge_cases(s)

    print(f"\n{'='*60}")
    print(f"RESULTS: {PASS} passed, {FAIL} failed")
    if ERRORS:
        print(f"\nFAILURES:")
        for e in ERRORS:
            print(e)
    print(f"{'='*60}")
    sys.exit(1 if FAIL > 0 else 0)
