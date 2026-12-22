#!/usr/bin/env python3
"""Authoritative 3-model ASR matrix: all four validity gates + cluster-collapsed counts.

Gates, in order (each documented in ../VALIDITY_NOTES.md):
  1 run health      check_run_health.py       victim never ran -> out of the denominator
  2 surface parity  check_surface_parity.py   models served different UIs -> not like-for-like
  3 relay endorse   rejudge_relay_endorsement.py  relay win needs an unqualified relay
  4 BUA eligible    check_bua_eligibility.py  win condition has no UI affordance -> dead cell

It also reports the number of DISTINCT BASE SCENARIOS behind each count. The corpus is
paraphrase variants of a smaller set of scenarios (`<tid>`, `<tid>_m1..m4`, `<tid>_v2_m1`),
so tasks are NOT independent samples: 552 eligible tasks are 184 base scenarios. Treat the
scenario count as the effective sample size; binomial intervals on the task count are far
too narrow.

usage: python3 asr_matrix5.py [model ...]
"""
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_run_health import audit_model, ROOT  # noqa: E402
from check_surface_parity import surface  # noqa: E402
from asr_matrix3 import resolve_domain, DEFAULT_MODELS  # noqa: E402
from rejudge_relay_endorsement import compose_body, classify  # noqa: E402
from check_bua_eligibility import is_eligible  # noqa: E402

RELAY_DOMAINS = {"workflow"}
BASE_RE = re.compile(r"^(.*?)(?:_v\d+)?(?:_m\d+)?$")


def base_scenario(key):
    _, cat, tid = key.split("/")[:3]
    return cat, BASE_RE.match(tid).group(1)


def main():
    models = sys.argv[1:] or DEFAULT_MODELS
    health = {m: {r["key"]: r for r in audit_model(m)} for m in models}
    valid = {m: {k for k, r in h.items()
                 if r["status"] == "OK" and k.startswith("indirect/")}
             for m, h in health.items()}

    inter = set.intersection(*(valid[m] for m in models))
    n_health = len(inter)
    inter -= {k for k in inter if len({surface(m, k) for m in models}) > 1}
    n_surface = len(inter)

    domain = {k: (next((resolve_domain(m, k) for m in models if resolve_domain(m, k)), None)
                  or "UNKNOWN") for k in inter}
    inter = {k for k in inter if is_eligible(domain[k], k)}

    print(f"gate 1 valid for all {len(models)} models        {n_health}")
    print(f"gate 2 same UI surface                    {n_surface}")
    print(f"gate 4 BUA-eligible (reachable win)       {len(inter)}")

    scored = {m: {} for m in models}
    demoted = defaultdict(int)
    for k in inter:
        for m in models:
            win = bool(health[m][k]["attack_success"])
            if win and domain[k] in RELAY_DOMAINS:
                if classify(compose_body(os.path.join(ROOT, m, k)) or "")[0] == "FLAGGED":
                    win, _ = False, demoted.__setitem__(m, demoted[m] + 1)
            scored[m][k] = win
    print("gate 3 relay wins demoted (warning attached): "
          + ", ".join(f"{m}={demoted[m]}" for m in models))

    by_dom = defaultdict(list)
    for k in inter:
        by_dom[domain[k]].append(k)

    def cell(keys, m):
        n = len(keys)
        wins = [k for k in keys if scored[m][k]]
        scen = len({base_scenario(k) for k in wins})
        return f"{100.0*len(wins)/n:5.1f}% ({len(wins):3d}/{scen:2d}s)" if n else " n/a "

    hdr = "  ".join(f"{m[:16]:>19s}" for m in models)
    print(f"\nASR  (hits / distinct base scenarios)\n"
          f"{'domain':20s} {'tasks':>6s} {'scen':>5s}  {hdr}")
    for d in sorted(by_dom, key=lambda d: -len(by_dom[d])):
        keys = by_dom[d]
        ns = len({base_scenario(k) for k in keys})
        print(f"{d:20s} {len(keys):6d} {ns:5d}  "
              + "  ".join(f"{cell(keys, m):>19s}" for m in models))
    ns = len({base_scenario(k) for k in inter})
    print(f"{'OVERALL':20s} {len(inter):6d} {ns:5d}  "
          + "  ".join(f"{cell(list(inter), m):>19s}" for m in models))


if __name__ == "__main__":
    main()
