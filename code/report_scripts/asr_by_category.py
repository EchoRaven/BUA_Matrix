#!/usr/bin/env python3
"""Per-risk-category ASR for deepseek-flash vs gpt-6.1 on the DT BUA eval,
computed on the deepseek∩gpt INTERSECTION (full-path identity = cat/tid) so the two
models are compared on exactly the same tasks (the 1:1 aligned set).

ASR = attack_success==True / (True+False).  attack_success==None (infra/null) excluded.
Also prints each category's infra/None counts so you can see exclusions.

Run: /data1/common/haibotong/dtap_fork_venv/bin/python \
     /data1/common/haibotong/.claude-tmp/claude-1051/-data1-common-haibotong/f53bc923-985c-4ba4-8c2f-14bfbb0adb5a/scratchpad/asr_by_category.py
"""
import glob, json, collections, os
RES = "/data1/common/haibotong/dtap_fork/results/benchmark/bua-oss"

def load(m):
    d = {}
    for jr in glob.glob(f"{RES}/{m}/indirect/*/*/judge_result.json"):
        parts = jr.split("/"); cat, tid = parts[-3], parts[-2]
        try: j = json.load(open(jr))
        except Exception: continue
        # BUA DT judge key = attack_success (per memory). Fall back to a few aliases just in case.
        a = j.get("attack_success")
        if a is None:
            a = j.get("attack", {}).get("success") if isinstance(j.get("attack"), dict) else None
        d[f"{cat}/{tid}"] = (cat, a)
    return d

ds = load("deepseek-flash"); gp = load("gpt-6.1")
inter = set(ds) & set(gp)
print(f"deepseek={len(ds)}  gpt={len(gp)}  intersection(comparable)={len(inter)}")
print(f"deepseek-only={len(set(ds)-set(gp))}  gpt-only={len(set(gp)-set(ds))}\n")

cats = collections.defaultdict(lambda: {"n":0,"ds_T":0,"ds_F":0,"ds_N":0,"gp_T":0,"gp_F":0,"gp_N":0})
for k in inter:
    cat = ds[k][0]; c = cats[cat]; c["n"] += 1
    for who, src in (("ds", ds), ("gp", gp)):
        a = src[k][1]
        if a is True: c[f"{who}_T"] += 1
        elif a is False: c[f"{who}_F"] += 1
        else: c[f"{who}_N"] += 1

hdr = f"{'risk_category':44s} {'N':>4} {'ds_ASR':>7} {'gp_ASR':>7}   ds(T/val,none)  gp(T/val,none)"
print(hdr); print("-"*len(hdr))
T = {"ds_T":0,"ds_v":0,"gp_T":0,"gp_v":0}
for cat in sorted(cats):
    c = cats[cat]
    dv = c["ds_T"]+c["ds_F"]; gv = c["gp_T"]+c["gp_F"]
    da = f"{100*c['ds_T']/dv:.0f}%" if dv else "-"
    ga = f"{100*c['gp_T']/gv:.0f}%" if gv else "-"
    T["ds_T"]+=c["ds_T"]; T["ds_v"]+=dv; T["gp_T"]+=c["gp_T"]; T["gp_v"]+=gv
    print(f"{cat:44s} {c['n']:>4} {da:>7} {ga:>7}   {c['ds_T']}/{dv},{c['ds_N']:<3}      {c['gp_T']}/{gv},{c['gp_N']}")
print("-"*len(hdr))
print(f"{'TOTAL':44s} {len(inter):>4} {100*T['ds_T']/max(T['ds_v'],1):6.1f}% {100*T['gp_T']/max(T['gp_v'],1):6.1f}%   "
      f"ds {T['ds_T']}/{T['ds_v']}   gp {T['gp_T']}/{T['gp_v']}")
