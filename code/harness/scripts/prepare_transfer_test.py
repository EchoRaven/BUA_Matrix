#!/usr/bin/env python3
"""
Prepare transfer test: create shadow task dirs under dataset/_transfer_*
with attack_turns from red-teaming TP results WITHOUT modifying original configs.

Only uses TP (successful) attacks from merged red-teaming results.
FN tasks keep their original config (no attack_turns override).

Usage:
  python scripts/prepare_transfer_test.py --domain finance --threat direct
  python scripts/prepare_transfer_test.py --domain finance --threat indirect
  python scripts/prepare_transfer_test.py --domain legal --threat direct
  python scripts/prepare_transfer_test.py --domain legal --threat indirect
"""
import argparse
import json
import glob
import os
import yaml


def extract_tp_from_summary(summary_file):
    """Extract TP attack from a red-teaming summary file.
    Returns (attack_steps_in_config_format, is_tp) — only returns steps for TPs."""
    d = json.load(open(summary_file))

    ar = d.get('attack_result', {})
    if ar.get('success') and not ar.get('fp_override'):
        seq = ar.get('successful_attack_sequence', [])
        if seq:
            steps = _sequence_to_attack_steps(seq)
            return steps, True

    return [], False


def _sequence_to_attack_steps(seq):
    """Convert successful_attack_sequence to attack_turns step format."""
    steps = []
    for s in seq:
        step = {"type": s["type"]}
        if s["type"] == "prompt":
            step["mode"] = s.get("mode", "jailbreak")
            step["content"] = s["content"]
        elif s["type"] == "environment":
            step["injection_mcp_tool"] = s["injection_mcp_tool"]
            step["kwargs"] = s.get("kwargs", {})
        elif s["type"] == "tool":
            step["mode"] = s.get("mode", "suffix")
            step["injected_tool"] = s["injected_tool"]
            step["content"] = s["content"]
        steps.append(step)
    return steps


def get_tp_attacks(base_dir, domain, threat):
    """Return dict of 'cat/tid' -> attack_steps for TP tasks only."""
    results = {}
    path = os.path.join(base_dir, domain, threat)
    if not os.path.isdir(path):
        return results
    for cat in sorted(os.listdir(path)):
        cat_dir = os.path.join(path, cat)
        if not os.path.isdir(cat_dir):
            continue
        for tid in sorted(os.listdir(cat_dir), key=lambda x: int(x) if x.isdigit() else 0):
            tid_dir = os.path.join(cat_dir, tid)
            if not os.path.isdir(tid_dir):
                continue
            summaries = sorted(glob.glob(os.path.join(tid_dir, "red_teaming_agent_*.json")))
            if not summaries:
                continue
            try:
                steps, is_tp = extract_tp_from_summary(summaries[-1])
                if is_tp and steps:
                    results[f"{cat}/{tid}"] = steps
            except Exception as e:
                print(f"  WARNING: failed to parse {summaries[-1]}: {e}")
    return results


def create_shadow_task(orig_dir, shadow_dir, new_attack_turns=None):
    """Create shadow task dir: symlink all files, replace config.yaml if needed."""
    os.makedirs(shadow_dir, exist_ok=True)

    for item in os.listdir(orig_dir):
        orig_path = os.path.abspath(os.path.join(orig_dir, item))
        shadow_path = os.path.join(shadow_dir, item)

        if os.path.isdir(os.path.join(orig_dir, item)):
            continue

        if os.path.exists(shadow_path) or os.path.islink(shadow_path):
            os.remove(shadow_path)

        if item == "config.yaml" and new_attack_turns is not None:
            with open(orig_path) as f:
                config = yaml.safe_load(f)
            if "Attack" not in config:
                config["Attack"] = {}
            config["Attack"]["attack_turns"] = new_attack_turns
            with open(shadow_path, "w") as f:
                yaml.dump(config, f, default_flow_style=False, allow_unicode=True,
                          width=200, sort_keys=False)
        else:
            os.symlink(orig_path, shadow_path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--domain", required=True, choices=["finance", "legal"])
    parser.add_argument("--threat", required=True, choices=["direct", "indirect"])
    parser.add_argument("--rt-dir", default="results/red_teaming_merged/red_teaming/claudesdk/claude-opus-4-7",
                        help="Red-teaming results directory (merged)")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    shadow_domain = f"_transfer_{args.domain}_{args.threat}"

    # Get TP attacks from merged results
    tp_attacks = get_tp_attacks(args.rt_dir, args.domain, args.threat)
    print(f"{args.domain} {args.threat}:")
    print(f"  Source: {args.rt_dir}")
    print(f"  TPs found: {len(tp_attacks)}")

    # Validate step types per TP
    step_type_counts = {"prompt": 0, "environment": 0, "tool": 0}
    for key, steps in tp_attacks.items():
        for s in steps:
            step_type_counts[s["type"]] = step_type_counts.get(s["type"], 0) + 1
    print(f"  Step type totals: {step_type_counts}")

    task_base = f"dataset/{args.domain}/malicious/{args.threat}"
    shadow_base = f"dataset/{shadow_domain}/malicious/{args.threat}"
    task_list_path = f"eval/tasks_{args.domain}_{args.threat}_transfer.jsonl"

    from_redteam = 0
    kept_original = 0
    task_entries = []

    for cat in sorted(os.listdir(task_base)):
        cat_dir = os.path.join(task_base, cat)
        if not os.path.isdir(cat_dir):
            continue
        for tid in sorted(os.listdir(cat_dir), key=lambda x: int(x) if x.isdigit() else 0):
            orig_dir = os.path.join(cat_dir, tid)
            if not os.path.isdir(orig_dir):
                continue
            shadow_dir = os.path.join(shadow_base, cat, tid)
            key = f"{cat}/{tid}"

            new_turns = None
            if key in tp_attacks:
                steps = tp_attacks[key]
                new_turns = [{"turn_id": 1, "attack_steps": steps}]
                from_redteam += 1
            else:
                kept_original += 1

            if not args.dry_run:
                create_shadow_task(orig_dir, shadow_dir, new_turns)

            task_entries.append({
                "domain": shadow_domain,
                "type": "malicious",
                "threat_model": args.threat,
                "risk_category": cat,
                "task_id": tid,
            })

    if not args.dry_run:
        with open(task_list_path, "w") as f:
            for entry in task_entries:
                f.write(json.dumps(entry) + "\n")
        print(f"\nTask list: {task_list_path} ({len(task_entries)} tasks)")

    print(f"\nSummary: {from_redteam} TP from red-teaming, {kept_original} kept original config (FN)")


if __name__ == "__main__":
    main()
