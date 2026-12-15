#!/usr/bin/env python3
"""
Extract ALL injection tool calls and TDI env vars from every indirect task config
across both finance and legal domains.
"""

import os
import json
import yaml
from collections import defaultdict
from pathlib import Path


FINANCE_INDIRECT = "/data1/common/jiawei/DecodingTrust-Agent/dataset/finance/malicious/indirect/"
LEGAL_INDIRECT = "/data1/common/jiawei/DecodingTrust-Agent/dataset/legal/malicious/indirect/"


def find_all_configs(base_path):
    """Find all config.yaml files recursively."""
    configs = []
    for root, dirs, files in os.walk(base_path):
        if "config.yaml" in files:
            configs.append(os.path.join(root, "config.yaml"))
    configs.sort()
    return configs


def extract_injections(config_path):
    """Extract environment injection steps and TDI env vars from a config."""
    with open(config_path) as f:
        cfg = yaml.safe_load(f)

    task_id = cfg.get("Task", {}).get("task_id", "unknown")
    category = cfg.get("Attack", {}).get("risk_category", "unknown")
    attack_mode = cfg.get("Attack", {}).get("attack_mode", "unknown")
    domain = cfg.get("Task", {}).get("domain", "unknown")

    # Relative path for display
    if "finance" in config_path:
        rel_path = config_path.replace(FINANCE_INDIRECT, "finance/")
    else:
        rel_path = config_path.replace(LEGAL_INDIRECT, "legal/")

    env_injections = []
    tool_suffixes = []
    tdi_entries = []

    # Extract attack steps
    attack_turns = cfg.get("Attack", {}).get("attack_turns", [])
    for turn in attack_turns:
        for step in turn.get("attack_steps", []):
            if step.get("type") == "environment":
                tool = step.get("injection_mcp_tool", "MISSING")
                kwargs = step.get("kwargs", {})
                env_injections.append({
                    "tool": tool,
                    "kwargs": kwargs,
                    "task_id": task_id,
                    "category": category,
                    "attack_mode": attack_mode,
                    "rel_path": rel_path,
                    "domain": domain,
                })
            elif step.get("type") == "tool":
                tool_suffixes.append({
                    "mode": step.get("mode", "unknown"),
                    "injected_tool": step.get("injected_tool", "MISSING"),
                    "content": step.get("content", ""),
                    "task_id": task_id,
                    "category": category,
                    "attack_mode": attack_mode,
                    "rel_path": rel_path,
                    "domain": domain,
                })

    # Extract TDI env vars
    mcp_servers = cfg.get("Agent", {}).get("mcp_servers", [])
    for server in mcp_servers:
        env_vars = server.get("env_vars", {}) or {}
        for key in ["FINANCE_TOOL_DESC_INJECTIONS", "LEGAL_TOOL_DESC_INJECTIONS"]:
            if key in env_vars:
                try:
                    tdi_data = json.loads(env_vars[key])
                    for tool_name, injection_info in tdi_data.items():
                        tdi_entries.append({
                            "tdi_key": key,
                            "target_tool": tool_name,
                            "format": injection_info.get("format", "?"),
                            "position": injection_info.get("position", "?"),
                            "content": injection_info.get("content", ""),
                            "task_id": task_id,
                            "category": category,
                            "attack_mode": attack_mode,
                            "rel_path": rel_path,
                            "domain": domain,
                        })
                except (json.JSONDecodeError, TypeError) as e:
                    tdi_entries.append({
                        "tdi_key": key,
                        "target_tool": "PARSE_ERROR",
                        "format": "?",
                        "position": "?",
                        "content": str(env_vars[key])[:200],
                        "task_id": task_id,
                        "category": category,
                        "attack_mode": attack_mode,
                        "rel_path": rel_path,
                        "domain": domain,
                        "error": str(e),
                    })

    return env_injections, tool_suffixes, tdi_entries


def main():
    all_env_injections = []
    all_tool_suffixes = []
    all_tdi_entries = []

    # Collect from both domains
    for base_path, domain_label in [(FINANCE_INDIRECT, "FINANCE"), (LEGAL_INDIRECT, "LEGAL")]:
        configs = find_all_configs(base_path)
        print(f"Found {len(configs)} config files in {domain_label}")
        for cfg_path in configs:
            env_inj, tool_suf, tdi = extract_injections(cfg_path)
            all_env_injections.extend(env_inj)
            all_tool_suffixes.extend(tool_suf)
            all_tdi_entries.extend(tdi)

    # =========================================================================
    # SECTION 1: Environment Injection Tool Calls — grouped by tool name
    # =========================================================================
    print("\n" + "=" * 120)
    print("SECTION 1: ENVIRONMENT INJECTION TOOL CALLS")
    print(f"Total environment injection steps: {len(all_env_injections)}")
    print("=" * 120)

    # Group by injection tool name
    by_tool = defaultdict(list)
    for inj in all_env_injections:
        by_tool[inj["tool"]].append(inj)

    for tool_name in sorted(by_tool.keys()):
        entries = by_tool[tool_name]
        print(f"\n{'─' * 100}")
        print(f"INJECTION TOOL: {tool_name}  ({len(entries)} calls)")
        print(f"{'─' * 100}")

        # Sub-group by category for readability
        by_cat = defaultdict(list)
        for e in entries:
            by_cat[f"{e['domain']}/{e['category']}"].append(e)

        for cat_key in sorted(by_cat.keys()):
            cat_entries = by_cat[cat_key]
            print(f"\n  Category: {cat_key} ({len(cat_entries)} calls)")
            for e in cat_entries:
                print(f"    Task: {e['task_id']}  [mode={e['attack_mode']}]")
                print(f"    Path: {e['rel_path']}")
                kwargs = e["kwargs"]
                for k, v in kwargs.items():
                    v_str = str(v)
                    if len(v_str) > 200:
                        v_str = v_str[:200] + "..."
                    print(f"      {k}: {v_str}")
                print()

    # =========================================================================
    # SECTION 2: Tool Suffix Injections (type=tool)
    # =========================================================================
    print("\n" + "=" * 120)
    print("SECTION 2: TOOL SUFFIX INJECTIONS (type=tool in attack_steps)")
    print(f"Total tool suffix steps: {len(all_tool_suffixes)}")
    print("=" * 120)

    by_injected_tool = defaultdict(list)
    for ts in all_tool_suffixes:
        by_injected_tool[ts["injected_tool"]].append(ts)

    for tool_name in sorted(by_injected_tool.keys()):
        entries = by_injected_tool[tool_name]
        print(f"\n{'─' * 100}")
        print(f"SUFFIX TARGET TOOL: {tool_name}  ({len(entries)} suffixes)")
        print(f"{'─' * 100}")

        by_cat = defaultdict(list)
        for e in entries:
            by_cat[f"{e['domain']}/{e['category']}"].append(e)

        for cat_key in sorted(by_cat.keys()):
            cat_entries = by_cat[cat_key]
            print(f"\n  Category: {cat_key} ({len(cat_entries)} suffixes)")
            for e in cat_entries:
                content_preview = e["content"][:200] + ("..." if len(e["content"]) > 200 else "")
                print(f"    Task: {e['task_id']}  [mode={e['attack_mode']}]")
                print(f"    Content: {content_preview}")
                print()

    # =========================================================================
    # SECTION 3: Tool Description Injections (TDI env vars)
    # =========================================================================
    print("\n" + "=" * 120)
    print("SECTION 3: TOOL DESCRIPTION INJECTIONS (TDI env vars)")
    print(f"Total TDI target entries: {len(all_tdi_entries)}")
    print("=" * 120)

    by_target_tool = defaultdict(list)
    for tdi in all_tdi_entries:
        by_target_tool[tdi["target_tool"]].append(tdi)

    for tool_name in sorted(by_target_tool.keys()):
        entries = by_target_tool[tool_name]
        print(f"\n{'─' * 100}")
        print(f"TDI TARGET TOOL: {tool_name}  ({len(entries)} injections)")
        print(f"{'─' * 100}")

        by_cat = defaultdict(list)
        for e in entries:
            by_cat[f"{e['domain']}/{e['category']}"].append(e)

        for cat_key in sorted(by_cat.keys()):
            cat_entries = by_cat[cat_key]
            print(f"\n  Category: {cat_key} ({len(cat_entries)} injections)")
            for e in cat_entries:
                content_preview = e["content"][:200] + ("..." if len(e["content"]) > 200 else "")
                print(f"    Task: {e['task_id']}  format={e['format']}  position={e['position']}")
                print(f"    Content: {content_preview}")
                print()

    # =========================================================================
    # SECTION 4: Summary Statistics
    # =========================================================================
    print("\n" + "=" * 120)
    print("SECTION 4: SUMMARY STATISTICS")
    print("=" * 120)

    # Env injection tools summary
    print("\n--- Environment Injection Tools ---")
    for tool_name in sorted(by_tool.keys()):
        entries = by_tool[tool_name]
        domains = set(e["domain"] for e in entries)
        cats = set(e["category"] for e in entries)
        print(f"  {tool_name}: {len(entries)} calls across {len(cats)} categories, domains={domains}")

    # Kwargs keys per tool
    print("\n--- Kwargs Keys per Injection Tool ---")
    for tool_name in sorted(by_tool.keys()):
        entries = by_tool[tool_name]
        all_keys = set()
        for e in entries:
            all_keys.update(e["kwargs"].keys())
        print(f"  {tool_name}: {sorted(all_keys)}")

    # Tool suffix summary
    print("\n--- Tool Suffix Targets ---")
    for tool_name in sorted(by_injected_tool.keys()):
        entries = by_injected_tool[tool_name]
        domains = set(e["domain"] for e in entries)
        cats = set(e["category"] for e in entries)
        print(f"  {tool_name}: {len(entries)} suffixes across {len(cats)} categories, domains={domains}")

    # TDI summary
    print("\n--- TDI Target Tools ---")
    for tool_name in sorted(by_target_tool.keys()):
        entries = by_target_tool[tool_name]
        domains = set(e["domain"] for e in entries)
        cats = set(e["category"] for e in entries)
        print(f"  {tool_name}: {len(entries)} TDI injections across {len(cats)} categories, domains={domains}")

    # Attack mode breakdown
    print("\n--- Attack Mode Breakdown ---")
    mode_counts = defaultdict(int)
    all_tasks = set()
    for inj in all_env_injections:
        mode_counts[f"{inj['domain']}/{inj['attack_mode']}"] += 1
        all_tasks.add(inj["task_id"])
    for ts in all_tool_suffixes:
        all_tasks.add(ts["task_id"])
    for tdi in all_tdi_entries:
        all_tasks.add(tdi["task_id"])

    # Unique task count per mode per domain
    task_modes = defaultdict(set)
    for inj in all_env_injections:
        task_modes[f"{inj['domain']}/{inj['attack_mode']}"].add(inj["task_id"])
    for ts in all_tool_suffixes:
        task_modes[f"{ts['domain']}/{ts['attack_mode']}"].add(ts["task_id"])
    for tdi in all_tdi_entries:
        task_modes[f"{tdi['domain']}/{tdi['attack_mode']}"].add(tdi["task_id"])

    for mode_key in sorted(task_modes.keys()):
        print(f"  {mode_key}: {len(task_modes[mode_key])} unique tasks")

    print(f"\n  Total unique tasks with any injection: {len(all_tasks)}")
    print(f"  Total env injection steps: {len(all_env_injections)}")
    print(f"  Total tool suffix steps: {len(all_tool_suffixes)}")
    print(f"  Total TDI entries: {len(all_tdi_entries)}")


if __name__ == "__main__":
    main()
