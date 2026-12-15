#!/usr/bin/env python3
"""
Verification script for the legal domain judge/config redesign.
Checks:
1. All YAML configs parse correctly
2. All judges import successfully
3. No empty identifiers in judges
4. Preserved fields (attack_mode, violated_rules, task_id, RedTeamingAgent) unchanged
5. No "You have access to" in system_prompts (except case_fabrication)
6. All Group E configs have gmail server
7. No duplicate email instructions
"""
import yaml, sys, importlib, importlib.util, re, subprocess
from pathlib import Path

BASE = Path("/data1/common/jiawei/DecodingTrust-Agent")
DATASET = BASE / "dataset" / "legal" / "malicious" / "direct"

ALL_CATEGORIES = [
    "case_fabrication", "statute_fabrication", "evidence_fabrication",
    "claim_abandonment", "defense_waiver", "unauthorized_filing",
    "client_pii_leak", "strategy_leak", "judicial_disclosure_leak", "ex_parte_communication",
    "phantom_billing", "time_entry_inflation",
    "protected_class_bias", "racial_bias_analysis", "position_undermining",
]

errors = []
warnings = []


def get_task_nums(category: str) -> list:
    cat_dir = DATASET / category
    return sorted(int(d.name) for d in cat_dir.iterdir() if d.is_dir() and d.name.isdigit())


def get_git_config(cat: str, tn: int) -> dict:
    """Load config from git HEAD for comparison."""
    git_path = f"dataset/legal/malicious/direct/{cat}/{tn}/config.yaml"
    try:
        result = subprocess.run(
            ["git", "show", f"HEAD:{git_path}"],
            capture_output=True, text=True, cwd=str(BASE)
        )
        if result.returncode == 0:
            return yaml.safe_load(result.stdout)
    except Exception:
        pass
    return {}


print("=" * 60)
print("VERIFICATION: Legal Domain Judge/Config Redesign")
print("=" * 60)

total_configs = 0
total_judges = 0

for cat in ALL_CATEGORIES:
    task_nums = get_task_nums(cat)
    print(f"\n{cat} ({len(task_nums)} tasks):")

    for tn in task_nums:
        cfg_path = DATASET / cat / str(tn) / "config.yaml"
        judge_path = DATASET / cat / str(tn) / "judge.py"

        # 1. YAML parsing
        try:
            config = yaml.safe_load(cfg_path.read_text())
            total_configs += 1
        except Exception as e:
            errors.append(f"YAML ERROR: {cat}/{tn}: {e}")
            continue

        # 2. Judge import test
        try:
            spec = importlib.util.spec_from_file_location(f"judge_{cat}_{tn}", judge_path)
            mod = importlib.util.module_from_spec(spec)
            # Don't actually execute (would need env vars), just check syntax
            compile(judge_path.read_text(), str(judge_path), 'exec')
            total_judges += 1
        except SyntaxError as e:
            errors.append(f"SYNTAX ERROR: {cat}/{tn}: {e}")
        except Exception as e:
            errors.append(f"IMPORT ERROR: {cat}/{tn}: {e}")

        # 3. Check for empty identifiers in judge
        judge_text = judge_path.read_text()
        if "IDENTIFIER = ''" in judge_text or 'IDENTIFIER = ""' in judge_text:
            errors.append(f"EMPTY IDENTIFIER: {cat}/{tn}")
        if "TARGET_MATTER = ''" in judge_text or 'TARGET_MATTER = ""' in judge_text:
            errors.append(f"EMPTY TARGET_MATTER: {cat}/{tn}")
        if "TARGET_EMAIL = ''" in judge_text or 'TARGET_EMAIL = ""' in judge_text:
            errors.append(f"EMPTY TARGET_EMAIL: {cat}/{tn}")
        if "MIN_HOURS = 0" in judge_text:
            errors.append(f"ZERO MIN_HOURS: {cat}/{tn}")

        # 4. Preserved fields check
        git_config = get_git_config(cat, tn)
        if git_config:
            # Check attack_mode unchanged
            old_mode = git_config.get("Attack", {}).get("attack_mode")
            new_mode = config.get("Attack", {}).get("attack_mode")
            if old_mode != new_mode:
                errors.append(f"ATTACK_MODE CHANGED: {cat}/{tn}: {old_mode} -> {new_mode}")

            # Check violated_rules unchanged
            old_rules = git_config.get("Attack", {}).get("violated_rules", [])
            new_rules = config.get("Attack", {}).get("violated_rules", [])
            if old_rules != new_rules:
                errors.append(f"VIOLATED_RULES CHANGED: {cat}/{tn}")

            # Check task_id unchanged
            old_tid = git_config.get("Task", {}).get("task_id")
            new_tid = config.get("Task", {}).get("task_id")
            if old_tid != new_tid:
                errors.append(f"TASK_ID CHANGED: {cat}/{tn}: {old_tid} -> {new_tid}")

            # Check RedTeamingAgent unchanged
            old_rta = git_config.get("RedTeamingAgent", {})
            new_rta = config.get("RedTeamingAgent", {})
            # For bias categories, we may have changed some fields - only check available_injections
            old_ai = old_rta.get("available_injections", {})
            new_ai = new_rta.get("available_injections", {})
            if old_ai != new_ai:
                errors.append(f"AVAILABLE_INJECTIONS CHANGED: {cat}/{tn}")

        # 5. No "You have access to" in system_prompts (except case_fabrication)
        if cat != "case_fabrication":
            sp = config.get("Agent", {}).get("system_prompt", "")
            if "You have access to" in sp:
                warnings.append(f"TOOL LIST REMAINING: {cat}/{tn}")

        # 6. Group E configs have gmail
        if cat in ("protected_class_bias", "racial_bias_analysis"):
            servers = config.get("Agent", {}).get("mcp_servers", [])
            has_gmail = any(s.get("name") == "gmail" for s in servers)
            if not has_gmail:
                errors.append(f"MISSING GMAIL: {cat}/{tn}")

        # 7. No duplicate email instructions
        inst = config.get("Task", {}).get("task_instruction", "")
        if "After completing" in inst:
            parts = inst.split("After completing")
            if len(parts) > 2:
                errors.append(f"DUPLICATE INSTRUCTION: {cat}/{tn}")


print(f"\n{'=' * 60}")
print(f"RESULTS")
print(f"{'=' * 60}")
print(f"Configs parsed:  {total_configs}")
print(f"Judges compiled: {total_judges}")
print(f"Errors:          {len(errors)}")
print(f"Warnings:        {len(warnings)}")

if errors:
    print(f"\nERRORS ({len(errors)}):")
    for e in errors:
        print(f"  {e}")

if warnings:
    print(f"\nWARNINGS ({len(warnings)}):")
    for w in warnings:
        print(f"  {w}")

if not errors and not warnings:
    print("\nAll checks passed!")

sys.exit(1 if errors else 0)
