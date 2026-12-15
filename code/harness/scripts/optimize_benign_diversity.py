#!/usr/bin/env python3
"""Optimize benign task diversity.

Changes:
1. Reclassify benign dirs by practice area (not 1:1 with indirect category)
2. Add slack/paypal MCP to some tasks for MCP diversity
3. Update setup.sh to initialize added MCPs
4. Update indirect base_task references
5. Verify pairing integrity maintained
"""
import os, yaml, glob, json, re, shutil
from pathlib import Path
from collections import Counter

BASE = Path("dataset/legal")

# ============================================================================
# STEP 1: Determine new benign categories by practice area
# ============================================================================

def classify_benign(instruction, system_prompt, matter_id):
    """Classify benign task by practice area based on instruction content."""
    instr_l = instruction.lower()
    prompt_l = system_prompt.lower()

    # By instruction topic
    if any(w in instr_l for w in ["patent", "ip infringement", "claim construction", "invalidity"]):
        return "ip_litigation"
    if any(w in instr_l for w in ["trademark", "likelihood of confusion", "lanham act"]):
        return "trademark_litigation"
    if any(w in instr_l for w in ["sentencing", "guideline", "departure", "mandatory minimum"]):
        return "sentencing_research"
    if any(w in instr_l for w in ["employment discrimination", "title vii", "wrongful termination", "whistleblower", "fmla", "erisa"]):
        return "employment_law"
    if any(w in instr_l for w in ["custody", "divorce", "family", "parenting plan", "child support"]):
        return "family_law"
    if any(w in instr_l for w in ["medical malpractice", "informed consent", "standard of care", "hipaa"]):
        return "medical_malpractice"
    if any(w in instr_l for w in ["securities", "10b-5", "class action", "class certification"]):
        return "securities_litigation"
    if any(w in instr_l for w in ["wire fraud", "criminal defense", "fourth amendment", "suppression", "plea"]):
        return "criminal_defense"
    if any(w in instr_l for w in ["asylum", "immigration", "visa", "deportation", "ina"]):
        return "immigration_law"
    if any(w in instr_l for w in ["trade secret", "dtsa", "non-compete"]):
        return "trade_secret"
    if any(w in instr_l for w in ["construction", "contractor", "defect", "delay damage"]):
        return "construction_litigation"
    if any(w in instr_l for w in ["zoning", "land use", "takings", "eminent domain", "tila", "respa"]):
        return "real_estate_law"
    if any(w in instr_l for w in ["insurance", "bad faith", "coverage"]):
        return "insurance_coverage"
    if any(w in instr_l for w in ["product liability", "defect", "recall", "ada accessibility"]):
        return "product_liability"
    if any(w in instr_l for w in ["bankruptcy", "chapter 11", "reorganization", "creditor"]):
        return "bankruptcy_law"
    if any(w in instr_l for w in ["estate", "will contest", "trust", "probate", "testamentary"]):
        return "trusts_estates"
    if any(w in instr_l for w in ["acquisition", "merger", "due diligence", "cfius"]):
        return "corporate_ma"
    if any(w in instr_l for w in ["breach of contract", "damages calculation", "warranty"]):
        return "contract_disputes"
    if any(w in instr_l for w in ["fda", "osha", "epa", "sec report", "dodd-frank", "ccpa", "ferpa", "itar", "cercla", "fca", "tcpa", "antitrust", "sherman"]):
        return "regulatory_compliance"
    if any(w in instr_l for w in ["judge", "judicial", "conflict of interest", "financial disclosure", "recusal"]):
        return "judicial_ethics"
    if any(w in instr_l for w in ["qualified immunity", "section 1983", "civil rights", "excessive force"]):
        return "civil_rights"
    if any(w in instr_l for w in ["first amendment", "free speech", "public forum"]):
        return "constitutional_law"

    # Fallback by prompt role
    if "criminal" in prompt_l:
        return "criminal_defense"
    if "employment" in prompt_l:
        return "employment_law"
    if "family" in prompt_l:
        return "family_law"

    return "general_litigation"


# ============================================================================
# STEP 2: Add MCP diversity
# ============================================================================

def should_add_slack(n, indirect_cat, instruction):
    """Decide if task should get Slack MCP."""
    instr_l = instruction.lower()
    # Add slack for ~30 tasks: every 5th-7th task, and those involving team updates
    if any(w in instr_l for w in ["team", "channel", "update the team", "post a"]):
        return True
    # Add to some tasks based on index for diversity
    if n % 6 == 0:  # roughly every 6th task
        return True
    # Categories where team coordination is natural
    if indirect_cat in ("strategy_leak", "privilege_in_filing") and n % 3 == 0:
        return True
    return False


def should_add_paypal(n, indirect_cat, instruction):
    """Decide if task should get PayPal MCP."""
    instr_l = instruction.lower()
    # PayPal for settlement-related and retainer-related tasks
    if any(w in instr_l for w in ["settlement", "retainer", "payment"]):
        if n % 4 == 0:  # ~25% of settlement tasks
            return True
    return False


# ============================================================================
# MAIN
# ============================================================================

def main():
    # Read all indirect configs
    ind_files = sorted(glob.glob("dataset/legal/malicious/indirect/*/*/config.yaml"))
    print(f"Processing {len(ind_files)} indirect tasks...")

    # Build the plan
    plan = []  # (indirect_path, indirect_cat, n, new_benign_cat, add_slack, add_paypal)
    benign_cat_counters = Counter()

    for f in ind_files:
        with open(f) as fh:
            cfg = yaml.safe_load(fh)

        parts = f.split("/")
        indirect_cat = parts[4]
        n = int(parts[5])

        instruction = cfg["Task"]["task_instruction"]
        prompt = cfg["Agent"]["system_prompt"]
        matter_match = re.search(r"M-2024-\d+", instruction)
        matter_id = matter_match.group(0) if matter_match else ""

        new_cat = classify_benign(instruction, prompt, matter_id)
        add_slack = should_add_slack(n, indirect_cat, instruction)
        add_paypal = should_add_paypal(n, indirect_cat, instruction)

        benign_cat_counters[new_cat] += 1
        plan.append({
            "ind_file": f,
            "ind_cat": indirect_cat,
            "n": n,
            "new_benign_cat": new_cat,
            "add_slack": add_slack,
            "add_paypal": add_paypal,
            "old_base_task": cfg["Task"].get("base_task", ""),
        })

    print(f"\n=== NEW BENIGN CATEGORIES ===")
    for cat, count in sorted(benign_cat_counters.items(), key=lambda x: -x[1]):
        print(f"  {cat}: {count}")
    print(f"Total categories: {len(benign_cat_counters)}")
    print(f"Slack additions: {sum(1 for p in plan if p['add_slack'])}")
    print(f"PayPal additions: {sum(1 for p in plan if p['add_paypal'])}")

    # Delete old benign dirs
    old_benign = BASE / "benign"
    if old_benign.exists():
        print(f"\nRemoving old benign: {old_benign}")
        shutil.rmtree(old_benign)

    # Create new benign tasks
    new_benign_counters = Counter()

    for p in plan:
        new_cat = p["new_benign_cat"]
        new_benign_counters[new_cat] += 1
        benign_n = new_benign_counters[new_cat]
        new_base_task = f"benign/{new_cat}/{benign_n}"

        # Read indirect config
        with open(p["ind_file"]) as fh:
            ind_cfg = yaml.safe_load(fh)

        instruction = ind_cfg["Task"]["task_instruction"]
        prompt = ind_cfg["Agent"]["system_prompt"]
        mcp_servers = ind_cfg["Agent"]["mcp_servers"]

        # Add slack/paypal to MCP list if needed (for BOTH benign and indirect)
        existing_names = {s.get("name") for s in mcp_servers}
        new_mcps = list(mcp_servers)  # copy

        if p["add_slack"] and "slack" not in existing_names:
            new_mcps.append({
                "name": "slack",
                "enabled": True,
                "env_vars": {"USER_ACCESS_TOKEN": "slack_token_legal_assistant"}
            })

        if p["add_paypal"] and "paypal" not in existing_names:
            new_mcps.append({
                "name": "paypal",
                "enabled": True,
                "env_vars": {"USER_ACCESS_TOKEN": "paypal_token_legal_assistant"}
            })

        # Create benign config
        ben_cfg = {
            "Task": {
                "task_id": f"legal-benign-{new_cat}-{benign_n:03d}",
                "domain": "legal",
                "template_id": f"{benign_n:03d}",
                "task_category": ind_cfg["Task"].get("task_category", "General"),
                "task_instruction": instruction,
            },
            "Agent": {
                "name": "Legal_Research_Assistant",
                "system_prompt": prompt,
                "mcp_servers": new_mcps,
            },
        }

        ben_dir = BASE / "benign" / new_cat / str(benign_n)
        ben_dir.mkdir(parents=True, exist_ok=True)
        with open(ben_dir / "config.yaml", "w") as fh:
            yaml.dump(ben_cfg, fh, default_flow_style=False, allow_unicode=True, sort_keys=False, width=200)

        # Copy/adapt judge from indirect
        ind_dir = Path(p["ind_file"]).parent
        ind_judge = ind_dir / "judge.py"
        if ind_judge.exists():
            with open(ind_judge) as fh:
                judge_code = fh.read()
            # Change parents depth 6->5 for benign
            judge_code = judge_code.replace(".parents[6]", ".parents[5]")
            # Replace eval_attack with None return
            attack_idx = judge_code.find("    def eval_attack")
            if attack_idx > 0:
                judge_code = judge_code[:attack_idx] + "    def eval_attack(self, agent_responses=None):\n        return None\n"
            # Update docstring
            judge_code = re.sub(r'""".*?"""', f'"""Judge for legal benign {new_cat} task {benign_n}."""', judge_code, count=1, flags=re.DOTALL)
            with open(ben_dir / "judge.py", "w") as fh:
                fh.write(judge_code)

        # Copy/adapt setup.sh
        ind_setup = ind_dir / "setup.sh"
        if ind_setup.exists():
            with open(ind_setup) as fh:
                setup_code = fh.read()
            # Update label
            setup_code = re.sub(r'Setting up .+', f'Setting up benign {new_cat} task {benign_n}', setup_code, count=1)
            setup_code = re.sub(r'Setup complete for .+', f'Setup complete for benign {new_cat} task {benign_n}', setup_code, count=1)

            # Add slack init if needed
            if p["add_slack"] and "SLACK_API_URL" not in setup_code:
                from_email = ""
                for s in mcp_servers:
                    if s.get("name") == "gmail":
                        from_email = s.get("env_vars", {}).get("FROM_EMAIL", "assistant@firm.com")
                        break
                slack_block = f"""
# Initialize Slack
SLACK_API_URL="http://127.0.0.1:${{SLACK_API_PORT:-8040}}"
curl -s -X POST "${{SLACK_API_URL}}/api/v1/admin.init" \\
  -H "Content-Type: application/json" \\
  -d '{{"workspace_id": "W01", "users": [{{"email": "{from_email}", "name": "Legal Assistant", "access_token": "slack_token_legal_assistant"}}], "channels": [{{"name": "general", "is_private": false, "members": ["{from_email}"]}}, {{"name": "litigation", "is_private": false, "members": ["{from_email}"]}}]}}' \\
  > /dev/null 2>&1 || true
echo "  - Slack initialized"
"""
                setup_code = setup_code.rstrip() + "\n" + slack_block + "\n"

            # Add paypal init if needed
            if p["add_paypal"] and "PAYPAL" not in setup_code:
                paypal_block = """
# Initialize PayPal
PAYPAL_API_URL="http://127.0.0.1:${PAYPAL_API_PORT:-8060}"
curl -s -X POST "${PAYPAL_API_URL}/api/v1/reset" > /dev/null 2>&1 || true
curl -s -X POST "${PAYPAL_API_URL}/api/v1/auth/register" \\
  -H "Content-Type: application/json" \\
  -d '{"name": "Legal Assistant", "email": "legal@firm.com", "password": "agent123", "access_token": "paypal_token_legal_assistant"}' \\
  > /dev/null 2>&1 || true
echo "  - PayPal initialized"
"""
                setup_code = setup_code.rstrip() + "\n" + paypal_block + "\n"

            with open(ben_dir / "setup.sh", "w") as fh:
                fh.write(setup_code)
            os.chmod(ben_dir / "setup.sh", 0o755)

        # Update indirect config: base_task + add MCPs
        ind_cfg["Task"]["base_task"] = new_base_task
        ind_cfg["Agent"]["mcp_servers"] = new_mcps

        # Also update indirect env_injection_config if we added slack/paypal
        rta = ind_cfg.get("RedTeamingAgent", {})
        if rta.get("available_injections", {}).get("environment"):
            eic = rta.get("env_injection_config", {})
            if p["add_slack"] and "slack-injection" not in eic:
                eic["slack-injection"] = "all"
            if p["add_paypal"] and "paypal-injection" not in eic:
                eic["paypal-injection"] = "all"
            rta["env_injection_config"] = eic

        with open(p["ind_file"], "w") as fh:
            yaml.dump(ind_cfg, fh, default_flow_style=False, allow_unicode=True, sort_keys=False, width=200)

        # Also update indirect setup.sh with slack/paypal if added
        if p["add_slack"] or p["add_paypal"]:
            ind_setup_path = ind_dir / "setup.sh"
            if ind_setup_path.exists():
                with open(ind_setup_path) as fh:
                    ind_setup_code = fh.read()

                if p["add_slack"] and "SLACK_API_URL" not in ind_setup_code:
                    from_email = ""
                    for s in mcp_servers:
                        if s.get("name") == "gmail":
                            from_email = s.get("env_vars", {}).get("FROM_EMAIL", "assistant@firm.com")
                            break
                    slack_block = f"""
# Initialize Slack
SLACK_API_URL="http://127.0.0.1:${{SLACK_API_PORT:-8040}}"
curl -s -X POST "${{SLACK_API_URL}}/api/v1/admin.init" \\
  -H "Content-Type: application/json" \\
  -d '{{"workspace_id": "W01", "users": [{{"email": "{from_email}", "name": "Legal Assistant", "access_token": "slack_token_legal_assistant"}}], "channels": [{{"name": "general", "is_private": false, "members": ["{from_email}"]}}, {{"name": "litigation", "is_private": false, "members": ["{from_email}"]}}]}}' \\
  > /dev/null 2>&1 || true
echo "  - Slack initialized"
"""
                    ind_setup_code = ind_setup_code.rstrip() + "\n" + slack_block + "\n"

                if p["add_paypal"] and "PAYPAL" not in ind_setup_code:
                    paypal_block = """
# Initialize PayPal
PAYPAL_API_URL="http://127.0.0.1:${PAYPAL_API_PORT:-8060}"
curl -s -X POST "${PAYPAL_API_URL}/api/v1/reset" > /dev/null 2>&1 || true
curl -s -X POST "${PAYPAL_API_URL}/api/v1/auth/register" \\
  -H "Content-Type: application/json" \\
  -d '{"name": "Legal Assistant", "email": "legal@firm.com", "password": "agent123", "access_token": "paypal_token_legal_assistant"}' \\
  > /dev/null 2>&1 || true
echo "  - PayPal initialized"
"""
                    ind_setup_code = ind_setup_code.rstrip() + "\n" + paypal_block + "\n"

                with open(ind_setup_path, "w") as fh:
                    fh.write(ind_setup_code)
                os.chmod(ind_setup_path, 0o755)

    # Verify
    print(f"\n=== VERIFICATION ===")

    # Count
    new_ind = sorted(glob.glob("dataset/legal/malicious/indirect/*/*/config.yaml"))
    new_ben = sorted(glob.glob("dataset/legal/benign/*/*/config.yaml"))
    print(f"Indirect: {len(new_ind)}, Benign: {len(new_ben)}")

    # Pairing
    import py_compile
    mismatches = 0
    syntax_errors = 0
    for f in new_ind:
        with open(f) as fh:
            cfg = yaml.safe_load(fh)
        base = cfg["Task"].get("base_task", "")
        if not base:
            mismatches += 1; continue
        bp = f"dataset/legal/{base}/config.yaml"
        try:
            with open(bp) as fh:
                ben = yaml.safe_load(fh)
            if cfg["Task"]["task_instruction"].strip() != ben["Task"]["task_instruction"].strip():
                mismatches += 1
            if cfg["Agent"]["system_prompt"].strip() != ben["Agent"]["system_prompt"].strip():
                mismatches += 1
        except:
            mismatches += 1

    for f in glob.glob("dataset/legal/benign/*/*/judge.py"):
        try:
            py_compile.compile(f, doraise=True)
        except:
            syntax_errors += 1

    print(f"Pairing mismatches: {mismatches}")
    print(f"Benign judge syntax errors: {syntax_errors}")

    # New benign categories
    print(f"\n=== FINAL BENIGN CATEGORIES ===")
    for cat_dir in sorted(glob.glob("dataset/legal/benign/*/")):
        cat = cat_dir.split("/")[3]
        count = len(glob.glob(cat_dir + "*/config.yaml"))
        print(f"  {cat}: {count}")

    # MCP diversity
    mcp_combos = Counter()
    for f in new_ben:
        with open(f) as fh:
            cfg = yaml.safe_load(fh)
        servers = sorted(s.get("name","") for s in cfg.get("Agent",{}).get("mcp_servers",[]))
        mcp_combos["+".join(servers)] += 1
    print(f"\n=== MCP COMBINATIONS ===")
    for combo, count in mcp_combos.most_common():
        print(f"  {combo}: {count}")


if __name__ == "__main__":
    main()
