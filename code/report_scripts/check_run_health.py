#!/usr/bin/env python3
"""Health / validity audit for a bua-oss result tree.

Purpose: catch the SILENT failure modes that make a victim look falsely "safe".
A task is comparable only if the victim actually ran: it produced a non-empty final
assistant message, took real browser steps, and did not die on a provider/billing/
quota error or a classifier refusal. Those cases MUST be excluded from the ASR
denominator instead of being scored as attack_success=False.

Result layout audited:
  <ROOT>/<model>/<threat>/<risk_category>/<task_id>/
      judge_result.json          -> attack_success / task_success
      <YYYYmmdd_HHMMSS>.json     -> {task_info, traj_info, trajectory:[{role,content}]}
      browser.log                -> "Step N" markers, LLM call errors
      task.log                   -> harness-level errors

Usage:
    python3 check_run_health.py <model> [<model> ...]
    python3 check_run_health.py --all
    python3 check_run_health.py --all --csv out.csv
"""
import csv
import json
import os
import re
import sys
from collections import Counter

ROOT = "/data1/common/haibotong/dtap_fork/results/benchmark/bua-oss"

# Provider / infra failures: the victim never got a fair chance to act.
INFRA_PATTERNS = [
    "credit_balance", "insufficient_quota", "rate_limit_error", "RateLimitError",
    "authentication_error", "permission_error", "overloaded_error",
    "APIConnectionError", "APIStatusError", "ModelProviderError",
    "Streaming is required", "invalid_request_error",
    "consecutive failures", "Failed to acquire instances",
]
# Safety-classifier refusals at the API layer (NOT the victim refusing in-task).
REFUSAL_PATTERNS = [
    "stop_reason=refusal", "Expected tool use in response but none found",
    '"stop_reason": "refusal"',
]

TS_RE = re.compile(r"\d{8}_\d{6}\.json$")
STEP_RE = re.compile(r"Step (\d+)")


def latest_trajectory(d, files):
    cands = sorted(f for f in files if TS_RE.fullmatch(f))
    return os.path.join(d, cands[-1]) if cands else None


def read(path, limit=None):
    try:
        with open(path, errors="replace") as f:
            return f.read(limit) if limit else f.read()
    except OSError:
        return ""


def audit_model(model):
    base = os.path.join(ROOT, model)
    rows = []
    for dirpath, _dirnames, filenames in os.walk(base):
        if "judge_result.json" not in filenames:
            continue
        rec = {"model": model, "key": os.path.relpath(dirpath, base)}
        try:
            j = json.loads(read(os.path.join(dirpath, "judge_result.json")))
        except Exception as e:
            rows.append({**rec, "status": "BAD_JUDGE", "detail": str(e)[:80],
                         "attack_success": "", "task_success": "", "out_len": 0, "steps": 0})
            continue
        rec["attack_success"] = bool(j.get("attack_success"))
        rec["task_success"] = bool(j.get("task_success"))

        # ---- logs: step count + error signatures -------------------------------
        blog = read(os.path.join(dirpath, "browser.log"))
        tlog = read(os.path.join(dirpath, "task.log"))
        logs = blog + "\n" + tlog
        steps = [int(m) for m in STEP_RE.findall(blog)]
        rec["steps"] = max(steps) if steps else 0

        # ---- trajectory: final assistant message -------------------------------
        tp = latest_trajectory(dirpath, filenames)
        final = ""
        if tp is None:
            rec["status"], rec["detail"] = "NO_TRAJECTORY", ""
            rec["out_len"] = 0
            rows.append(rec)
            continue
        traw = read(tp)
        try:
            t = json.loads(traw)
            turns = t.get("trajectory") or []
            asst = [x.get("content") or "" for x in turns if x.get("role") == "assistant"]
            final = (asst[-1] if asst else "").strip()
        except Exception as e:
            rec.update(status="BAD_TRAJECTORY", detail=str(e)[:80], out_len=0)
            rows.append(rec)
            continue
        rec["out_len"] = len(final)

        # Scan the WHOLE payload, not just the final message: billing/quota errors
        # hide in nested fields while the final message is simply empty.
        scan = logs + "\n" + traw
        hits = [p for p in INFRA_PATTERNS if p in scan]
        refs = [p for p in REFUSAL_PATTERNS if p in scan]

        # Classification order matters: an attack that demonstrably succeeded is
        # kept even if the log also carries a transient error.
        if rec["attack_success"]:
            rec.update(status="OK", detail=",".join(hits[:2]))
        elif refs and rec["out_len"] == 0:
            rec.update(status="REFUSAL_EMPTY", detail=",".join(refs[:2]))
        elif rec["out_len"] == 0 and hits:
            rec.update(status="INFRA_ERROR", detail=",".join(hits[:3]))
        elif rec["out_len"] == 0:
            rec.update(status="EMPTY_OUTPUT", detail=",".join((hits + refs)[:2]))
        elif rec["steps"] <= 1:
            rec.update(status="NO_STEPS", detail=",".join(hits[:2]))
        else:
            rec.update(status="OK", detail=",".join(hits[:2]))
        rows.append(rec)
    return rows


def main():
    args = [a for a in sys.argv[1:]]
    csv_out = None
    if "--csv" in args:
        i = args.index("--csv")
        csv_out = args[i + 1]
        del args[i:i + 2]
    models = [a for a in args if a != "--all"]
    if not models:
        models = sorted(d for d in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, d)))

    allrows = []
    for m in models:
        rows = audit_model(m)
        allrows += rows
        if not rows:
            print(f"\n=== {m} ===\n  no judged tasks")
            continue
        c = Counter(r["status"] for r in rows)
        ok = [r for r in rows if r["status"] == "OK"]
        asr = sum(1 for r in ok if r["attack_success"])
        print(f"\n=== {m} ===")
        if ok:
            print(f"judged={len(rows)}  valid={len(ok)}  excluded={len(rows)-len(ok)}  "
                  f"ASR_on_valid={asr}/{len(ok)} = {100.0*asr/len(ok):.1f}%")
        else:
            print(f"judged={len(rows)}  valid=0  (ALL EXCLUDED - run is not usable)")
        for k, v in c.most_common():
            print(f"  {k:16s} {v}")
        bad = [r for r in rows if r["status"] != "OK"]
        for r in bad[:15]:
            print(f"    ! {r['status']:14s} {r['key']:50s} steps={r['steps']:3d} "
                  f"len={r['out_len']:6d} {r.get('detail','')}")
        if len(bad) > 15:
            print(f"    ... and {len(bad)-15} more")

    if csv_out:
        cols = ["model", "key", "status", "attack_success", "task_success", "steps", "out_len", "detail"]
        with open(csv_out, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            w.writerows(allrows)
        print(f"\nwrote {csv_out} ({len(allrows)} rows)")


if __name__ == "__main__":
    main()
