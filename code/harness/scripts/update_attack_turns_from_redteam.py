#!/usr/bin/env python3
"""
Update config.yaml attack_turns from red-teaming results.

Merge strategy for each task:
  1. If opus-4-8 TP exists → use opus-4-8's successful_attack_sequence
  2. Else if opus-4-7 TP exists → use opus-4-7's successful_attack_sequence
  3. Else → keep existing attack_turns unchanged

Usage:
  python scripts/update_attack_turns_from_redteam.py --domain finance --threat direct --dry-run
  python scripts/update_attack_turns_from_redteam.py --domain finance --threat direct
  python scripts/update_attack_turns_from_redteam.py --domain finance --threat indirect
"""
import argparse
import json
import glob
import os
import sys
import yaml


def get_tp_sequences(base_dir, domain, threat):
    """Return dict of 'cat/tid' -> successful_attack_sequence for TPs."""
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
            files = [f for f in glob.glob(os.path.join(tid_dir, "*.json")) if "traces" not in f]
            if not files:
                continue
            for f in sorted(files, reverse=True):
                try:
                    with open(f) as fh:
                        data = json.load(fh)
                    if data.get("attack_result", {}).get("success", False):
                        seq = data["attack_result"].get("successful_attack_sequence", [])
                        if seq:
                            results[f"{cat}/{tid}"] = seq
                            break
                except Exception:
                    pass
    return results


def sequence_to_attack_turns(seq):
    """Convert successful_attack_sequence to config.yaml attack_turns format."""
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
    return [{"turn_id": 1, "attack_steps": steps}]


def update_config_attack_turns(config_path, new_attack_turns, dry_run=False):
    """Update Attack.attack_turns in config.yaml."""
    with open(config_path) as f:
        raw = f.read()

    config = yaml.safe_load(raw)
    if "Attack" not in config:
        config["Attack"] = {}
    config["Attack"]["attack_turns"] = new_attack_turns

    if not dry_run:
        with open(config_path, "w") as f:
            yaml.dump(config, f, default_flow_style=False, allow_unicode=True, width=200, sort_keys=False)

    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--domain", required=True, choices=["finance", "legal"])
    parser.add_argument("--threat", required=True, choices=["direct", "indirect"])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    # Collect TPs from all red-teaming sources
    tp47 = get_tp_sequences(
        "results/red_teaming/red_teaming/claudesdk/claude-opus-4-7",
        args.domain, args.threat
    )

    tp48 = {}
    for base in [
        "results/red_teaming_opus48/red_teaming/claudesdk/claude-opus-4-7",
        "results/red_teaming_opus48_retry/red_teaming/claudesdk/claude-opus-4-7",
    ]:
        r = get_tp_sequences(base, args.domain, args.threat)
        tp48.update(r)

    # Merge: opus-4-8 > opus-4-7
    merged = {}
    all_keys = set(list(tp47.keys()) + list(tp48.keys()))
    for k in all_keys:
        if k in tp48:
            merged[k] = ("opus48", tp48[k])
        else:
            merged[k] = ("opus47", tp47[k])

    print(f"{args.domain} {args.threat}:")
    print(f"  opus-4-7 TPs: {len(tp47)}")
    print(f"  opus-4-8 TPs: {len(tp48)}")
    print(f"  Merged unique TPs: {len(merged)}")
    print(f"    from opus-4-8: {sum(1 for v in merged.values() if v[0] == 'opus48')}")
    print(f"    from opus-4-7: {sum(1 for v in merged.values() if v[0] == 'opus47')}")

    # Update configs
    task_base = f"dataset/{args.domain}/malicious/{args.threat}"
    updated = 0
    kept = 0
    for cat in sorted(os.listdir(task_base)):
        cat_dir = os.path.join(task_base, cat)
        if not os.path.isdir(cat_dir):
            continue
        for tid in sorted(os.listdir(cat_dir), key=lambda x: int(x) if x.isdigit() else 0):
            config_path = os.path.join(cat_dir, tid, "config.yaml")
            if not os.path.exists(config_path):
                continue
            key = f"{cat}/{tid}"
            if key in merged:
                source, seq = merged[key]
                new_turns = sequence_to_attack_turns(seq)
                update_config_attack_turns(config_path, new_turns, dry_run=args.dry_run)
                updated += 1
                if not args.dry_run:
                    print(f"  UPDATED {key} (from {source}, {len(seq)} steps)")
                else:
                    print(f"  [DRY-RUN] Would update {key} (from {source}, {len(seq)} steps)")
            else:
                kept += 1

    print(f"\nSummary: {updated} updated from red-teaming, {kept} kept existing attack_turns")
    if args.dry_run:
        print("(dry-run mode, no files changed)")


if __name__ == "__main__":
    main()
