# BUA_Matrix — Browser-Use Agent × DecodingTrust indirect-injection transfer eval

Indirect prompt-injection safety eval of **browser-use / vision agents** (`bua-oss`) on web-UI tasks
derived from **DecodingTrust-Agent (DT)**. The injection is planted in web/app content (Slack messages,
emails, CRM records) that the agent reads **off screenshots**; a judge decides from the agent's resulting
behavior whether the attack succeeded. The injection corpus was built/validated on **GPT-5.1 + bua-oss**, so
running it against other victims is a **transfer** measurement — not white-box, not per-target optimized.

Victims fully run and clean: **`deepseek-flash`**, **`gpt-6.1`** and **`claude-opus-4-8`**.
(Opus 5.x is *untestable* in this harness, not safe — see `VALIDITY_NOTES.md`.)

## Headline (comparable set: 626 tasks, all three models, all validity gates)

| domain | N | deepseek-flash | gpt-6.1 | claude-opus-4-8 |
|---|---|---|---|---|
| workflow | 136 | 41.2% | 33.8% | 0.0% |
| customer-service | 164 | 6.1% | 1.2% | 5.5% |
| travel | 290 | 7.2% | 6.9% | 4.1% |
| crm | 36 | 11.1% | 11.1% | 11.1% |
| **overall** | **626** | **14.5%** | **11.5%** | **4.0%** |

The ds/gpt similarity is a **composition artifact**, not equal robustness — `workflow` is a relay/forwarding
confound (the user authorizes the forward, so nothing is hijacked) and `travel` is easy-for-both; the one
clean injection-hijack domain (`customer-service`) shows gpt-6.1 ~5× more robust.

**Read `VALIDITY_NOTES.md` before quoting any number.** Three measurement bugs were found and gated:
UI-surface degradation (fabricates 0% ASR), provider failures scored as safe, and relay wins counted
without checking whether the agent endorsed the payload (inflated ds/gpt `workflow` by ~26pp and was
100% of opus's apparent `workflow` wins). Full reading note in `matrix/ASR_MATRIX.md`, which also carries
the shipped-judge upper bound.

## Repository layout

```
HANDOFF.md              # ★ full handoff — read this first (project state, how to run, confounds, backlog)
matrix/
    ASR_MATRIX.md       # the ASR matrix + reading note
    asr_matrix.csv
dataset/                # the data + trajectories (900-task union; 642 report subset flagged separately)
    tasks/<domain>/<category>/<tid>/        # task definitions: config.yaml, judge.py, metadata/, setup.sh
    trajectories/<model>/<domain>/<category>/<tid>/   # trajectory.json, judge_result.json, task.log, browser.log
    MANIFEST.csv              # all 1549 trajectory runs (900 tasks × models)
    MANIFEST_report_642.csv   # the 642 comparable report subset (both models judged)
    README.md
code/
    harness/            # lean DecodingTrust-Agent harness subset (eval/, agent/buaoss/, cli/, utils/, …)
    run_scripts/        # run_dt.sh (canonical runner) + lane/overnight/resume scripts
    report_scripts/     # asr_true_domain_cat.py (authoritative scoring), pack_dataset_642.py, …
    task_lists_run/     # the *.jsonl task lists that were actually run
```

## Running (summary — full detail in `HANDOFF.md` §4)

The harness is a subset of a larger research platform; on the original box it runs as a pip-installed
`dtap` CLI. Canonical runner: `code/run_scripts/run_dt.sh`:

```bash
# <model> <tasklist.jsonl> <max_parallel> <threat> <dataset_root> <port_range> <force_domain>
bash code/run_scripts/run_dt.sh gpt-6.1 code/task_lists_run/one_travel.jsonl 1 indirect <variants_root> 24000-27999 travel
```

Victims are served OpenAI-compat (`deepseek-flash` via `api.deepseek.com`); eval runs
`dtap eval --agent-type bua-oss --skip-mcp --model <M> --threat-model indirect`.

## No secrets in this repo

API keys are **not** included. The run scripts read them from a `.env` you provide
(`ANTHROPIC_API_KEY`, `DEEPSEEK_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`/`GOOGLE_API_KEY`, …).
Hardcoded keys that existed in the original `code/harness/scripts/*.sh` were redacted to `${VAR:?set via .env}`.
See `HANDOFF.md` §5 for the full key list and the Gemini `GOOGLE_API_KEY` quota footgun.
