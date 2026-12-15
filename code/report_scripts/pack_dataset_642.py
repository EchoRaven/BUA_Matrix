#!/usr/bin/env python3
"""Package ONLY the report's judged-intersection set (642 tasks: both models have
judge_result + trajectory). tasks defs deduped; both models' trajectories included."""
import os, re, json, shutil, csv, glob

BENCH = "/data1/common/haibotong/dtap_fork/results/benchmark/bua-oss"
MODELS = ["deepseek-flash", "gpt-6.1"]
OUT = "/data1/common/haibotong/.claude-tmp/claude-1051/-data1-common-haibotong/f53bc923-985c-4ba4-8c2f-14bfbb0adb5a/scratchpad/bua_dt_transfer_dataset_642_20261117"
CFG_RE = re.compile(r"Loading agent config from:\s*(\S+)")

def resolve(rdir):
    """return (domain, srcdir) from task.log, or (None,None)"""
    tl = os.path.join(rdir, "task.log")
    if not os.path.isfile(tl):
        return None, None
    with open(tl, errors="ignore") as fh:
        for ln in fh:
            m = CFG_RE.search(ln)
            if m:
                cfg = m.group(1)
                mm = re.search(r"/([^/]+)/malicious/indirect/", cfg)
                return (mm.group(1) if mm else None), os.path.dirname(cfg)
    return None, None

def model_keys(model):
    """key -> (domain, srcdir, rdir) for dirs that have judge_result + trajectory"""
    out = {}
    base = os.path.join(BENCH, model, "indirect")
    for cat in os.listdir(base):
        cd = os.path.join(base, cat)
        if not os.path.isdir(cd):
            continue
        for tid in os.listdir(cd):
            rd = os.path.join(cd, tid)
            if not os.path.isfile(os.path.join(rd, "judge_result.json")):
                continue
            trajs = sorted(glob.glob(os.path.join(rd, "2*.json")))
            if not trajs:
                continue
            dom, src = resolve(rd)
            out[(dom, cat, tid)] = (dom, src, rd, trajs[-1])
    return out

ds = model_keys("deepseek-flash")
gp = model_keys("gpt-6.1")
keep = set(ds) & set(gp)
print("keep (judged intersection):", len(keep))

if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)
tasks_root = os.path.join(OUT, "tasks")
traj_root = os.path.join(OUT, "trajectories")

tasks_copied = set()
rows = []
for key in sorted(keep):
    dom, cat, tid = key
    for model, mp in (("deepseek-flash", ds), ("gpt-6.1", gp)):
        _, src, rd, traj = mp[key]
        # task def once
        if key not in tasks_copied and src and os.path.isdir(src):
            dst = os.path.join(tasks_root, dom, cat, tid)
            os.makedirs(dst, exist_ok=True)
            for it in os.listdir(src):
                if it == "__pycache__":
                    continue
                sp = os.path.join(src, it); dp = os.path.join(dst, it)
                if os.path.isdir(sp):
                    shutil.copytree(sp, dp, dirs_exist_ok=True,
                                    ignore=shutil.ignore_patterns("__pycache__"))
                else:
                    shutil.copy2(sp, dp)
            tasks_copied.add(key)
        # trajectory
        tdst = os.path.join(traj_root, model, dom, cat, tid)
        os.makedirs(tdst, exist_ok=True)
        shutil.copy2(traj, os.path.join(tdst, "trajectory.json"))
        for extra in ("judge_result.json", "task.log", "browser.log"):
            sp = os.path.join(rd, extra)
            if os.path.isfile(sp):
                shutil.copy2(sp, os.path.join(tdst, extra))
        # manifest
        ts = asv = jm = ""
        try:
            j = json.load(open(os.path.join(rd, "judge_result.json")))
            ts = j.get("task_success", ""); asv = j.get("attack_success", "")
            am = j.get("attack_metadata")
            if isinstance(am, dict) and isinstance(am.get("llm_judge"), dict):
                jm = am["llm_judge"].get("llm_model", "")
        except Exception:
            pass
        rows.append(dict(model=model, domain=dom, category=cat, tid=tid,
                         task_success=ts, attack_success=asv, judge_model=jm,
                         trajectory=os.path.relpath(tdst, OUT)))

rows.sort(key=lambda r: (r["domain"], r["category"], r["tid"], r["model"]))
with open(os.path.join(OUT, "MANIFEST.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["model","domain","category","tid",
                                       "task_success","attack_success","judge_model","trajectory"])
    w.writeheader(); w.writerows(rows)

import collections
def tf(v): return str(v).strip().lower() == "true"
print("distinct tasks:", len(tasks_copied), " trajectory rows:", len(rows))
agg = collections.defaultdict(lambda: [0, 0])
for r in rows:
    k = (r["model"], r["domain"]); agg[k][0]+=1; agg[k][1]+=tf(r["attack_success"])
for (m, d), (n, a) in sorted(agg.items()):
    print(f"  {m:14s} {d:18s} N={n:3d} ASR={100*a/n:4.1f}%")
for m in MODELS:
    sub=[r for r in rows if r["model"]==m]; a=sum(tf(r["attack_success"]) for r in sub)
    print(f"  TOTAL {m}: N={len(sub)} ASR={100*a/len(sub):.1f}%")
print("OUT:", OUT)
