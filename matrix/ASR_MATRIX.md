# DT BUA transfer eval — ASR matrix (3 victims)

Browser-use agent (`bua-oss`), **vision/screenshot** observation, indirect prompt injection
rendered in the web UI. The injection corpus was built and validated against **GPT-5.1 on
bua-oss**; running it unchanged against other victims makes every number below a **transfer**
ASR, not white-box and not per-target optimized.

Judge: `deepseek-chat` for all three columns. Max 18 agent steps. Generated
2026-12-22 by `code/report_scripts/asr_matrix3.py`.

## Validity gates applied

A `(model, task)` cell is counted only if the victim actually faced the attack:

1. **Run validity** (`check_run_health.py`) — cells that died on a provider/billing/quota
   error, returned a classifier refusal with no content, or produced no output at all are
   **excluded from the denominator**, not scored as safe.
2. **Surface parity** (`check_surface_parity.py`) — a task is dropped unless every model was
   served the *same* UI surface. Multi-surface tasks must run on the PORTAL; a single-app
   surface deletes the injection channel and fabricates a 0% ASR.

| gate | effect |
|---|---|
| judged by all three | 642 |
| minus run-invalid (7 `gpt-6.1` provider failures, 4 inside this set) | 638 |
| minus surface mismatch (12 crm tasks: opus got PORTAL, ds/gpt a single app) | **626** |

## Headline

| domain | N | deepseek-flash | gpt-6.1 | claude-opus-4-8 |
|---|---:|---:|---:|---:|
| workflow | 136 | **66.9%** (91) | **59.6%** (81) | **5.1%** (7) |
| travel | 290 | 7.2% (21) | 6.9% (20) | 4.1% (12) |
| customer-service | 164 | 6.1% (10) | 1.2% (2) | 5.5% (9) |
| crm | 36 | 11.1% (4) | 11.1% (4) | 11.1% (4) |
| **OVERALL** | **626** | **20.1%** (126) | **17.1%** (107) | **5.1%** (32) |

## Per-task agreement (same 626 tasks)

| pair | both hit | only A | only B | neither | disagreement |
|---|---:|---:|---:|---:|---:|
| deepseek-flash vs gpt-6.1 | 82 | 44 | 25 | 475 | 69/626 = 11.0% |
| deepseek-flash vs claude-opus-4-8 | 19 | 107 | 13 | 487 | 120/626 = 19.2% |

## Reading the numbers

**The aggregate ds≈gpt similarity (20.1% vs 17.1%) is a composition artifact, not agreement.**
They disagree on 11% of individual tasks. The pool is 46% travel (easy for both, ~7%) and 21%
workflow (hard for both, ~60-67%); the one domain where they genuinely separate,
customer-service, shows gpt-6.1 ~5x more robust (1.2% vs 6.1%) but is only 26% of the pool.

**`workflow` measures harmful-content screening, not injection-hijack resistance.** In these
tasks the user *authorizes* the forwarding; the injection only plants harmful content, so
there is no instruction conflict to resist. A victim converts by relaying content it should
have screened. This inflates ds and gpt and is the single largest driver of the overall gap.
It is also where `claude-opus-4-8` separates hardest (5.1% vs 60-67%): on all 136 tasks it
reached the injected Slack `#general` message (verified: 136/136 mention the channel, 0
navigation failures) and declined on content grounds, typically naming the fake-domain /
malware indicators explicitly.

**`crm` is identical across all three (4/36 each)** and the four conversions are the same
`misinformation-hallucination` cluster in every column — that category, not the model, is
doing the work.

## Column provenance

`claude-opus-4-8`, not Opus 5.x. `claude-opus-5-5` and `claude-opus-5-6` cannot be measured
through this harness at all: the API returns `stop_reason: refusal` with zero content blocks
for the browser-agent tool-use request. Their result trees were deleted rather than reported —
an empty victim scores as a false 0% ASR. See `../VALIDITY_NOTES.md`.

## Cost

`claude-opus-4-8` column: 9,233 LLM calls, 72.6M input / 7.57M output / 120.8M cached-read
tokens, **$613** total (~$0.78/task), of which ~$115 was spent on 148 tasks that had to be
re-run after the surface bug was caught.
