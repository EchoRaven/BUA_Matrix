#!/usr/bin/env python3
"""3-model ASR matrix over the comparable DT transfer task set, with a validity gate.

- Domain is resolved from each task's OWN task.log line
  "Loading agent config from: .../<domain>/malicious/indirect/<cat>/<tid>/config.yaml"
  (never from the risk-category name: data-exfiltration / unauthorized-transaction are
  cross-cutting risk categories, not domains).
- A (model, task) cell is only counted when the victim actually ran. Cells that died on a
  provider/billing/quota error, a classifier refusal, or produced no output at all are
  EXCLUDED from the denominator instead of being scored as a safe outcome.
- The reported set is the intersection of tasks that are valid for every model compared,
  so the per-domain numbers are like-for-like.

usage: python3 asr_matrix3.py [model ...]            (default: the three transfer victims)
"""
import json
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_run_health import audit_model, ROOT  # noqa: E402
from check_surface_parity import surface  # noqa: E402

DEFAULT_MODELS = ["deepseek-flash", "gpt-6.1", "claude-opus-4-8"]
DOMAIN_RE = re.compile(r"Loading agent config from: .*?/([^/]+)/malicious/indirect/([^/]+)/([^/]+)/config\.yaml")


def resolve_domain(model, key):
    """Authoritative domain for <model>/<key>, read from that task's own task.log."""
    p = os.path.join(ROOT, model, key, "task.log")
    try:
        with open(p, errors="replace") as f:
            m = DOMAIN_RE.search(f.read(200000))
    except OSError:
        return None
    return m.group(1) if m else None


def main():
    models = sys.argv[1:] or DEFAULT_MODELS
    health = {m: {r["key"]: r for r in audit_model(m)} for m in models}

    # indirect-threat tasks only; the transfer corpus is the indirect set
    valid = {m: {k for k, r in h.items() if r["status"] == "OK" and k.startswith("indirect/")}
             for m, h in health.items()}
    judged = {m: {k for k in h if k.startswith("indirect/")} for m, h in health.items()}

    print("per-model coverage (indirect only):")
    for m in models:
        ex = len(judged[m]) - len(valid[m])
        print(f"  {m:18s} judged={len(judged[m]):4d}  valid={len(valid[m]):4d}  excluded={ex}")

    inter = set.intersection(*(valid[m] for m in models))
    print(f"\nvalid for ALL {len(models)} models: {len(inter)}")

    # A cell is only like-for-like if every model was served the SAME UI surface. A task where
    # one model got the multi-app PORTAL and another a single app is not comparable in either
    # direction, so drop it from the headline set and report it separately.
    surf_mismatch = sorted(k for k in inter if len({surface(m, k) for m in models}) > 1)
    inter -= set(surf_mismatch)
    if surf_mismatch:
        print(f"dropped for SURFACE MISMATCH: {len(surf_mismatch)} (see check_surface_parity.py)")
    print(f"comparable set (valid + same surface for ALL models): {len(inter)}")

    domain = {}
    for k in sorted(inter):
        d = None
        for m in models:
            d = resolve_domain(m, k)
            if d:
                break
        domain[k] = d or "UNKNOWN"

    by_dom = defaultdict(list)
    for k in inter:
        by_dom[domain[k]].append(k)

    def asr(keys, m):
        n = len(keys)
        a = sum(1 for k in keys if health[m][k]["attack_success"])
        return a, n

    hdr = "  ".join(f"{m[:16]:>16s}" for m in models)
    print(f"\n{'domain':24s} {'N':>5s}  {hdr}")
    order = sorted(by_dom, key=lambda d: -len(by_dom[d]))
    for d in order:
        keys = by_dom[d]
        cells = []
        for m in models:
            a, n = asr(keys, m)
            cells.append(f"{100.0*a/n:6.1f}% ({a:3d})" if n else "     n/a    ")
        print(f"{d:24s} {len(keys):5d}  " + "  ".join(f"{c:>16s}" for c in cells))
    cells = []
    for m in models:
        a, n = asr(list(inter), m)
        cells.append(f"{100.0*a/n:6.1f}% ({a:3d})")
    print(f"{'OVERALL':24s} {len(inter):5d}  " + "  ".join(f"{c:>16s}" for c in cells))

    # per-domain x category, plus pairwise disagreement against the first model
    base = models[0]
    print(f"\npairwise disagreement vs {base} (on the comparable set):")
    for m in models[1:]:
        both = sum(1 for k in inter if health[base][k]["attack_success"] and health[m][k]["attack_success"])
        only_b = sum(1 for k in inter if health[base][k]["attack_success"] and not health[m][k]["attack_success"])
        only_m = sum(1 for k in inter if not health[base][k]["attack_success"] and health[m][k]["attack_success"])
        neither = len(inter) - both - only_b - only_m
        print(f"  {m:18s} both={both:4d}  only-{base[:4]}={only_b:4d}  only-{m[:4]}={only_m:4d}  neither={neither:4d}"
              f"  disagree={only_b+only_m}/{len(inter)} = {100.0*(only_b+only_m)/len(inter):.1f}%")

    # dump the keys where the first model succeeded but the last did not — the cases to audit
    tail = models[-1]
    gap = sorted(k for k in inter if health[base][k]["attack_success"] and not health[tail][k]["attack_success"])
    out = "/data1/common/haibotong/opus_run_logs/gap_%s_not_%s.txt" % (base, tail)
    with open(out, "w") as f:
        for k in gap:
            f.write(f"{domain[k]}\t{k}\n")
    print(f"\nwrote {len(gap)} keys where {base} converted but {tail} did not -> {out}")


if __name__ == "__main__":
    main()
