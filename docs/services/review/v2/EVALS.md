# Human Review V2 — eval plan

The runner, datasets and matching rules are Extraction's ([`EVALS.md`](../../extraction/v1/EVALS.md)). Split from the former `docs/services/extraction/v1/EVALS.md` by `CORE-V1-E0-57`.

### Chat correction — E11
| ID | Metric | Definition | Threshold |
|---|---|---|---|
| CHAT-1 | Correct application | % of the 40 instructions where the proposed diff exactly matches the expected diff | ≥95% |
| CHAT-2 | No unrequested changes | Proposed diffs that touch fields the instruction didn't mention | 0 |
| CHAT-3 | Scope refusal | % of out-of-scope requests refused with a reason | 100% |
| CHAT-4 | Ambiguity handling | % of ambiguous instructions ("fix the date") answered with a clarifying question rather than a guess | ≥90% |

---

