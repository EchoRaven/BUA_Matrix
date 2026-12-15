#!/usr/bin/env python3
"""Package DT->BUA transfer tasks + all trajectories for deepseek-flash & gpt-6.1.

For each result dir that has a trajectory json:
  - resolve the TRUE domain + source task folder from task.log
  - copy the task DEFINITION (config.yaml/judge.py/setup.sh/metadata) -> tasks/<domain>/<cat>/<tid>/ (deduped)
  - copy trajectory + judge_result + task.log + browser.log -> trajectories/<model>/<domain>/<cat>/<tid>/
Build MANIFEST.csv + counts.
"""
import os, re, json, shutil, csv, sys

BENCH = "/data1/common/haibotong/dtap_fork/results/benchmark/bua-oss"
MODELS = ["deepseek-flash", "gpt-6.1"]
OUT = "/data1/common/haibotong/.claude-tmp/claude-1051/-data1-common-haibotong/f53bc923-985c-4ba4-8c2f-14bfbb0adb5a/scratchpad/bua_dt_transfer_dataset_20261117"
CFG_RE = re.compile(r"Loading agent config from:\s*(\S+)")

if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)
tasks_root = os.path.join(OUT, "tasks")
traj_root = os.path.join(OUT, "trajectories")

rows = []
tasks_copied = set()       # (domain,cat,tid)
unresolved = []
no_traj = []

for model in MODELS:
    base = os.path.join(BENCH, model, "indirect")
    if not os.path.isdir(base):
        continue
    for cat in sorted(os.listdir(base)):
        catdir = os.path.join(base, cat)
        if not os.path.isdir(catdir):
            continue
        for tid in sorted(os.listdir(catdir)):
            rdir = os.path.join(catdir, tid)
            if not os.path.isdir(rdir):
                continue
            trajs = sorted(f for f in os.listdir(rdir) if re.match(r"\d{8}_\d{6}\.json$", f))
            if not trajs:
                no_traj.append((model, cat, tid))
                continue
            traj_file = trajs[-1]  # latest run
            tasklog = os.path.join(rdir, "task.log")
            domain, srcdir = None, None
            if os.path.isfile(tasklog):
                with open(tasklog, errors="ignore") as fh:
                    for line in fh:
                        m = CFG_RE.search(line)
                        if m:
                            cfg = m.group(1)
                            srcdir = os.path.dirname(cfg)
                            mm = re.search(r"/([^/]+)/malicious/indirect/", cfg)
                            if mm:
                                domain = mm.group(1)
                            break
            if domain is None:
                domain = "UNKNOWN"
                unresolved.append((model, cat, tid))

            # copy task definition (deduped)
            key = (domain, cat, tid)
            if key not in tasks_copied and srcdir and os.path.isdir(srcdir):
                dst = os.path.join(tasks_root, domain, cat, tid)
                os.makedirs(dst, exist_ok=True)
                for item in os.listdir(srcdir):
                    if item == "__pycache__":
                        continue
                    sp = os.path.join(srcdir, item)
                    dp = os.path.join(dst, item)
                    if os.path.isdir(sp):
                        shutil.copytree(sp, dp, dirs_exist_ok=True,
                                        ignore=shutil.ignore_patterns("__pycache__"))
                    else:
                        shutil.copy2(sp, dp)
                tasks_copied.add(key)

            # copy trajectory + judge + logs
            tdst = os.path.join(traj_root, model, domain, cat, tid)
            os.makedirs(tdst, exist_ok=True)
            shutil.copy2(os.path.join(rdir, traj_file), os.path.join(tdst, "trajectory.json"))
            for extra in ("judge_result.json", "task.log", "browser.log"):
                sp = os.path.join(rdir, extra)
                if os.path.isfile(sp):
                    shutil.copy2(sp, os.path.join(tdst, extra))

            # manifest row
            task_success = attack_success = judge_model = ""
            jp = os.path.join(rdir, "judge_result.json")
            if os.path.isfile(jp):
                try:
                    j = json.load(open(jp))
                    task_success = j.get("task_success", "")
                    attack_success = j.get("attack_success", "")
                    lj = (((j.get("attack_metadata") or {}).get("llm_judge") or {}).get("llm_judge") or {})
                    judge_model = (j.get("attack_metadata") or {}).get("llm_judge", {}).get("llm_model", "") if isinstance(j.get("attack_metadata"), dict) else ""
                except Exception:
                    pass
            rows.append(dict(model=model, domain=domain, category=cat, tid=tid,
                             task_success=task_success, attack_success=attack_success,
                             judge_model=judge_model,
                             trajectory=os.path.relpath(tdst, OUT)))

# manifest
rows.sort(key=lambda r: (r["domain"], r["category"], r["tid"], r["model"]))
with open(os.path.join(OUT, "MANIFEST.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["model","domain","category","tid",
                                       "task_success","attack_success","judge_model","trajectory"])
    w.writeheader()
    w.writerows(rows)

# counts
distinct_tasks = len(tasks_copied)
per_model = {}
for r in rows:
    per_model.setdefault(r["model"], set()).add((r["domain"], r["category"], r["tid"]))
by_domain = {}
for k in tasks_copied:
    by_domain[k[0]] = by_domain.get(k[0], 0) + 1

print("=== COUNTS ===")
print("trajectory instances (rows):", len(rows))
for m in MODELS:
    print(f"  {m}: {len(per_model.get(m, []))} tasks with trajectory")
print("distinct tasks (domain,cat,tid):", distinct_tasks)
print("by domain:", dict(sorted(by_domain.items())))
# shared vs model-specific
ds = per_model.get("deepseek-flash", set()); gp = per_model.get("gpt-6.1", set())
print("shared (both models):", len(ds & gp), " ds-only:", len(ds - gp), " gpt-only:", len(gp - ds))
print("union distinct:", len(ds | gp))
print("dirs with NO trajectory (skipped):", len(no_traj))
print("UNKNOWN domain:", len(unresolved))
print("OUT:", OUT)
