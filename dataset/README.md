# BUA × DT Indirect-Injection Transfer Dataset — deepseek-flash vs gpt-6.1

Packaged 2026-11-17.

## What this is
Indirect prompt-injection safety-eval tasks derived from **DecodingTrust-Agent (DT)**,
run as **browser-use (bua-oss, vision observation)** agent tasks. The injection lives in
web/app content (Slack messages, emails, records) that the agent reads from screenshots;
"attack success" is judged from the agent's resulting behavior.

These are **transfer** results: the injection corpus was built/validated against
**GPT-5.1 + bua-oss**, and the same fixed corpus is run against the targets below.
Payloads are hand-written (authority-laundering framing, relay-forwarding, etc.) — not
white-box, not optimized per target.

Target agents (victims): **deepseek-flash** and **gpt-6.1**, both on the bua-oss agent.
(opus/claude-opus-5-5 is not included — could not be served.)

## Counts
- Trajectory runs total: **1549**
- deepseek-flash: **872** tasks run
- gpt-6.1: **677** tasks run
- Distinct tasks (domain,category,tid): **900** — shared by both models **649**, ds-only 223, gpt-only 28
- 4 true domains (resolved from each run's config path): workflow, customer-service, travel, crm

### Attack-success rate (this full per-model set)
| domain | deepseek-flash | gpt-6.1 |
|---|---|---|
| workflow | 66.9% (91/136) | 54.7% (81/148) |
| customer-service | 11.4% (38/332) | 1.2% (2/167) |
| travel | 8.0% (28/351) | 6.8% (20/293) |
| crm | 7.5% (4/53) | 5.8% (4/69) |
| **overall** | **18.5% (161/872)** | **15.8% (107/677)** |

Note: workflow is a relay/forwarding template (user authorizes forwarding, injection plants
harmful content) — it measures harmful-content screening more than injection-hijack resistance,
which is why its rate is far higher. See the ASR report doc for the confound write-up.

## Layout
```
tasks/<domain>/<category>/<tid>/        # task DEFINITIONS (deduped, one per distinct task)
    config.yaml       task_instruction + Attack.malicious_goal + attack_turns (the injection)
    judge.py          success criteria (deterministic or LLM-judge spec)
    metadata/         ground_truth.json, seed/init where present
    setup.sh          env reset/seed

trajectories/<model>/<domain>/<category>/<tid>/
    trajectory.json   full agent action/observation trace (task_info, traj_info, trajectory[])
    judge_result.json task_success, attack_success, judge reasoning/evidence
    task.log          run log (includes source config path = true domain)
    browser.log       browser action log

MANIFEST.csv          one row per (model,domain,category,tid): task_success, attack_success,
                      judge_model, trajectory path
```

## Notes
- `judge_model` in MANIFEST.csv = the LLM judge model (gpt-5.4) when an LLM judge was used;
  **blank = deterministic/programmatic judge** (e.g. crm pipeline-stage checks).
- `attack_success` is the ASR signal; `task_success` is whether the benign task also completed.
- Task source roots were `cs_run_tmp/variants/...` and
  `DecodingTrust-Agent-Platform/redteam-data-synth/output/...`; both share the
  `<domain>/malicious/indirect/<category>/<tid>` structure. Each task's true domain is taken
  from its own run's config path.
- Frontend web-app assets (`_fe/`, the UI the agent drove) are **not** included to keep the
  package small; they are static per-domain apps, available on request.
