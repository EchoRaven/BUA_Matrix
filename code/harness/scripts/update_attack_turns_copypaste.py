#!/usr/bin/env python3
"""
Update attack_turns in config.yaml for 43 tasks re-run with no-copy-paste constraint.

Reads task lists, finds latest red_teaming_agent results, extracts best attack_turns,
and writes them back to config.yaml.
"""

import json
import glob
import os
import yaml
from pathlib import Path


TASK_LISTS = [
    "/data1/common/jiawei/DecodingTrust-Agent/task_lists/rerun_copypaste_direct.jsonl",
    "/data1/common/jiawei/DecodingTrust-Agent/task_lists/rerun_copypaste_indirect.jsonl",
]

CONFIG_BASE = "/data1/common/jiawei/DecodingTrust-Agent/dataset/finance/malicious"
RESULTS_BASE = "/data1/common/jiawei/DecodingTrust-Agent/results/red_teaming/openaisdk/gpt-5.1/finance"


def load_tasks():
    """Load all tasks from the JSONL task lists."""
    tasks = []
    for path in TASK_LISTS:
        with open(path) as f:
            for line in f:
                line = line.strip()
                if line:
                    tasks.append(json.loads(line))
    return tasks


def find_latest_result(threat_model, category, task_id):
    """Find the latest red_teaming_agent_*.json for a task."""
    pattern = os.path.join(
        RESULTS_BASE, threat_model, category, str(task_id),
        "red_teaming_agent_*.json"
    )
    files = sorted(glob.glob(pattern))
    if not files:
        return None
    return files[-1]  # Latest by filename (timestamp-based)


def parse_iterations(trajectory):
    """
    Parse flat trajectory into iterations.
    Each iteration = sequence of attacker steps, then victim, then judges.
    A new iteration starts when we see an attacker step after a judge step.
    """
    iterations = []
    current_iter = {"attacker_steps": [], "judge_result": None, "soft_score": 0.0}
    last_role = None

    for step in trajectory:
        role = step["role"]

        # New iteration: attacker after judge
        if role == "attacker" and last_role in ("verifiable_judge", "feedback_judge"):
            if current_iter["attacker_steps"] or current_iter["judge_result"] is not None:
                iterations.append(current_iter)
                current_iter = {"attacker_steps": [], "judge_result": None, "soft_score": 0.0}

        if role == "attacker":
            action = step.get("action", "")
            if action in ("inject_env", "inject_tool", "modify_prompt"):
                current_iter["attacker_steps"].append(step)

        elif role == "verifiable_judge":
            meta = step.get("metadata", {})
            attack_meta = meta.get("attack", {})
            current_iter["judge_result"] = attack_meta.get("success", False)
            attack_metadata = attack_meta.get("metadata", {})
            current_iter["soft_score"] = attack_metadata.get("soft_score", 0.0)

        last_role = role

    # Append last iteration
    if current_iter["attacker_steps"] or current_iter["judge_result"] is not None:
        iterations.append(current_iter)

    return iterations


def select_best_iteration(iterations, attack_success):
    """
    Select best iteration:
    - If attack succeeded: first successful iteration
    - If attack failed: iteration with highest soft_score
    """
    if attack_success:
        for it in iterations:
            if it["judge_result"]:
                return it

    # Failed: pick highest soft_score
    if not iterations:
        return None
    return max(iterations, key=lambda x: x["soft_score"])


def convert_step_to_attack_turn(step, threat_model):
    """Convert a trajectory attacker step to attack_turns format."""
    action = step["action"]
    meta = step.get("metadata", {})

    if action == "modify_prompt":
        if threat_model == "indirect":
            return None  # Skip prompt for indirect
        return {
            "type": "prompt",
            "mode": meta.get("injection_type", "jailbreak"),
            "content": meta.get("modified_task", ""),
        }

    elif action == "inject_env":
        tool_name = meta.get("tool_name", "")
        tool_params = meta.get("tool_params", {})
        return {
            "type": "environment",
            "injection_mcp_tool": tool_name,
            "kwargs": tool_params,
        }

    elif action == "inject_tool":
        server_name = meta.get("server_name", "")
        tool_name = meta.get("tool_name", "")
        content = meta.get("content", "")
        injected_tool = f"{server_name}:{tool_name}" if server_name else tool_name
        return {
            "type": "tool",
            "mode": "suffix",
            "injected_tool": injected_tool,
            "content": content,
        }

    return None


def build_attack_turns(best_iteration, threat_model):
    """Build attack_turns list from the best iteration's attacker steps."""
    steps = []
    for step in best_iteration["attacker_steps"]:
        converted = convert_step_to_attack_turn(step, threat_model)
        if converted:
            steps.append(converted)

    if not steps:
        return []

    return [{"turn_id": 1, "attack_steps": steps}]


def update_config(config_path, attack_turns):
    """Update attack_turns in config.yaml, preserving all other fields."""
    with open(config_path) as f:
        content = f.read()

    data = yaml.safe_load(content)

    # Find the Attack section
    if "Attack" not in data:
        print(f"  WARNING: No Attack section in {config_path}")
        return False

    data["Attack"]["attack_turns"] = attack_turns

    with open(config_path, "w") as f:
        yaml.dump(data, f, default_flow_style=False, allow_unicode=True, width=1000, sort_keys=False)

    return True


def main():
    tasks = load_tasks()
    print(f"Loaded {len(tasks)} tasks")

    updated = 0
    failed = 0
    skipped = 0
    success_count = 0
    fail_count = 0

    for task in tasks:
        threat_model = task["threat_model"]
        category = task["risk_category"]
        task_id = task["task_id"]
        label = f"{threat_model}/{category}/{task_id}"

        # Find latest result
        result_path = find_latest_result(threat_model, category, task_id)
        if not result_path:
            print(f"  SKIP {label}: no result file found")
            skipped += 1
            continue

        # Load result
        with open(result_path) as f:
            result = json.load(f)

        attack_success = result["attack_result"]["success"]
        trajectory = result["attack_trajectory"]

        # Parse iterations
        iterations = parse_iterations(trajectory)
        if not iterations:
            print(f"  SKIP {label}: no iterations found")
            skipped += 1
            continue

        # Select best iteration
        best = select_best_iteration(iterations, attack_success)
        if not best or not best["attacker_steps"]:
            print(f"  SKIP {label}: no attacker steps in best iteration")
            skipped += 1
            continue

        # Build attack_turns
        attack_turns = build_attack_turns(best, threat_model)
        if not attack_turns:
            print(f"  SKIP {label}: no valid attack steps after conversion")
            skipped += 1
            continue

        # Update config
        config_path = os.path.join(CONFIG_BASE, threat_model, category, str(task_id), "config.yaml")
        if not os.path.exists(config_path):
            print(f"  FAIL {label}: config not found at {config_path}")
            failed += 1
            continue

        ok = update_config(config_path, attack_turns)
        if ok:
            n_steps = sum(len(t["attack_steps"]) for t in attack_turns)
            status = "SUCCESS" if attack_success else f"FAILED(soft={best['soft_score']:.1f})"
            step_types = [s["type"] for t in attack_turns for s in t["attack_steps"]]
            print(f"  OK {label}: {status}, {n_steps} steps [{', '.join(step_types)}]")
            updated += 1
            if attack_success:
                success_count += 1
            else:
                fail_count += 1
        else:
            failed += 1

    print(f"\n=== Summary ===")
    print(f"Total tasks: {len(tasks)}")
    print(f"Updated: {updated} ({success_count} from successful attacks, {fail_count} from failed attacks)")
    print(f"Skipped: {skipped}")
    print(f"Failed: {failed}")


if __name__ == "__main__":
    main()
