# ASR Matrix — BUA × DT indirect-injection (transfer)

Victim browser-use (`bua-oss`, vision) agents. ASR = attack-success rate. Corpus built/validated on GPT-5.1 + bua-oss, run as transfer against the victims below.

## Report set — 642 tasks, both models judged

| domain | N | deepseek-flash | gpt-6.1 |
|---|---|---|---|
| workflow | 136 | 66.9% (91) | 59.6% (81) |
| customer-service | 164 | 6.1% (10) | 1.2% (2) |
| travel | 290 | 7.2% (21) | 6.9% (20) |
| crm | 52 | 7.7% (4) | 7.7% (4) |
| **overall** | **642** | **19.6% (126)** | **16.7% (107)** |

## Reading note

Overall similarity is a **composition artifact**, not equal robustness:
- `workflow` is a relay/forwarding confound (agent is authorized to forward; no instruction conflict) → measures harmful-content screening, not injection resistance; inflates both models.
- `travel` (45% of pool) is easy-for-both (~7%); `crm` wins are one `misinformation-hallucination` cluster.
- The one clean injection-hijack domain, `customer-service`, shows **gpt-6.1 ~5× more robust** (1.2% vs 6.1%) — the expected stronger-model signal, but only 26% of the pool.
- Per-task the two models disagree on **69/642 (10.7%)** → results are independent (no cross-model contamination). See `../HANDOFF.md` §6 for full validity checks.

## Full per-model set (900-task union, informational)

| model | tasks run | attack_success | ASR |
|---|---|---|---|
| deepseek-flash | 872 | 161 | 18.5% |
| gpt-6.1 | 677 | 107 | 15.8% |

