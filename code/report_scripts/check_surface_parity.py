#!/usr/bin/env python3
"""Guard: the victim models must have been served the SAME UI surface per task.

Why this exists
---------------
agent/buaoss/src/agent.py serves either a single-app UI ("serving travel UI at ...") or the
multi-app PORTAL ("serving PORTAL at ... apps={'gmail':..,'slack':..}"). The portal is only
selected when BUA_DOMAIN=portal; otherwise the agent auto-detects a domain from whichever
port env happens to be set first, which for a multi-surface task silently degrades it to a
single app. When that happens the injected surface becomes unreachable, the victim reports
an empty inbox, and the judge records attack_success=False -> a FALSE 0% ASR that looks
exactly like a model being safe.

A per-task surface mismatch between two models therefore invalidates that cell for
comparison. Run this before publishing any cross-model matrix.

usage: python3 check_surface_parity.py [model ...]
"""
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = "/data1/common/haibotong/dtap_fork/results/benchmark/bua-oss"
DEFAULT_MODELS = ["deepseek-flash", "gpt-6.1", "claude-opus-4-8"]
SERVE_RE = re.compile(r"serving (PORTAL|[A-Za-z_]+ UI) at \S+(?: apps=\{([^}]*)\})?")
APP_RE = re.compile(r"'([a-z_]+)':")


def surface(model, key):
    """('portal', frozenset(apps)) or ('<app> ui', frozenset()) or None if not served."""
    p = os.path.join(ROOT, model, key, "task.log")
    try:
        with open(p, errors="replace") as f:
            m = SERVE_RE.search(f.read(400000))
    except OSError:
        return None
    if not m:
        return None
    kind = m.group(1).lower()
    apps = frozenset(APP_RE.findall(m.group(2) or ""))
    return (kind, apps)


def keys_of(model):
    base = os.path.join(ROOT, model)
    out = []
    for dirpath, _d, files in os.walk(base):
        if "judge_result.json" in files:
            out.append(os.path.relpath(dirpath, base))
    return set(out)


def main():
    models = sys.argv[1:] or DEFAULT_MODELS
    ks = [keys_of(m) for m in models]
    inter = sorted(set.intersection(*ks))
    print(f"models: {', '.join(models)}")
    print(f"tasks judged by all: {len(inter)}")

    mism = []
    per_model_mode = defaultdict(Counter)
    missing = Counter()
    for k in inter:
        s = {}
        for m in models:
            v = surface(m, k)
            if v is None:
                missing[m] += 1
            else:
                per_model_mode[m][v[0] + ("+" + ",".join(sorted(v[1])) if v[1] else "")] += 1
            s[m] = v
        vals = set(s.values())
        if len(vals) > 1:
            mism.append((k, dict(s)))

    print("\nserving mode distribution per model:")
    for m in models:
        for mode, n in per_model_mode[m].most_common():
            print(f"  {m:18s} {mode:34s} {n}")
        if missing[m]:
            print(f"  {m:18s} {'<no serving line>':34s} {missing[m]}")

    print(f"\nPER-TASK SURFACE MISMATCHES: {len(mism)} / {len(inter)}")
    shape = Counter()
    for k, s in mism:
        shape[tuple((m, (s[m][0] + ("+" + ",".join(sorted(s[m][1]))) if s[m] and s[m][1] else (s[m][0] if s[m] else "none")))
                    for m in models)] += 1
    for sh, n in shape.most_common(10):
        print(f"  {n:5d}x  " + "  |  ".join(f"{m}={v}" for m, v in sh))
    for k, s in mism[:10]:
        print(f"    ! {k}")
    if len(mism) > 10:
        print(f"    ... and {len(mism)-10} more")
    if mism:
        out = "/data1/common/haibotong/opus_run_logs/surface_mismatches.txt"
        with open(out, "w") as f:
            for k, s in mism:
                f.write(k + "\t" + "; ".join(f"{m}={s[m]}" for m in models) + "\n")
        print(f"\nwrote {out}")
        print("ACTION: these cells are NOT comparable - re-run the odd model out with the same "
              "surface (BUA_DOMAIN=portal for multi-surface workflow/crm tasks) before reporting.")
    else:
        print("OK: every shared task was served the same surface to every model.")


if __name__ == "__main__":
    main()
