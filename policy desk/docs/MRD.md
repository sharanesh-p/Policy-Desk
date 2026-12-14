# Market requirements: PolicyDesk

> **Status of evidence:** No live staff interviews have been recorded yet. Every user/pilot target below is marked **assumed** until replaced with real interview and pilot measurements. Automated test and evaluation baselines run on the local `offline-extractive` model are marked **measured**.

## Problem
Employees waste time hunting through scattered policy documents or messaging HR, IT, and Finance for routine rules (such as leave allowances, travel caps, or payment limits). Replies from colleagues are slow, inconsistent, and hard to verify, while support staff answer the same policy questions repeatedly.

## Users (who the product is for)
| User | Core need | Current workaround & pain |
| --- | --- | --- |
| Employee | A fast, accurate policy answer with the exact document and section cited | Searches shared folders or pings HR/IT/Finance and waits for a reply |
| Support agent | Fewer repeat questions and properly categorized, complete tickets | Answers identical questions daily and manually re-routes vague tickets |
| Administrator | Access control by tenant/department, predictable AI cost, and an audit trail | Cannot enforce document boundaries in ad-hoc chat or see usage and cost |

## Alternatives, including doing nothing
| Option | Strengths | Weaknesses |
| --- | --- | --- |
| Do nothing | Zero build or model cost (`$0` **[MEASURED]**) | Slow answers and repeat helpdesk interruptions continue |
| Better folder search or static FAQ page | Cheap and deterministic | Staff still read whole documents and get no guided ticket handoff |
| Buy a third-party SaaS Q&A bot | Fast initial setup | Per-seat cost, external data residency, and harder department-level access control |
| Build PolicyDesk | Enforces department access before retrieval, shows citations, drafts tickets only with user confirmation | Engineering, maintenance, and live LLM API costs |

## Product intent (one sentence)
Employees ask a policy question and receive a short, cited answer drawn strictly from documents they are allowed to read—or draft a routed helpdesk ticket when no allowed document answers it.

## Success measures
### Pilot targets (to verify with real users)
- At least `60%` **[ASSUMED]** of real employee pilot questions receive an answer with a valid citation.
- Repeat policy questions sent to the helpdesk drop by `30%` **[ASSUMED]** after `1` month **[ASSUMED]** of pilot use.
- `0` **[ASSUMED]** answers expose text from a document the user is not permitted to read.
- Median time for an employee to get a verified answer drops below `1` minute **[ASSUMED]** (compared with `10`–`30` minutes **[ASSUMED]** waiting on manual search or chat).

### Local engineering baseline (`python -m scripts.evaluate` & `python -m scripts.trace_matrix`)
- `50` **[MEASURED]** golden evaluation cases pass on `offline-extractive` + `offline-hashing-256` with `1.0` **[MEASURED]** status, citation, fact, and hostile-prompt blocking accuracy, `0` **[MEASURED]** access leaks, and `14.8` ms **[MEASURED]** p95 latency.
- `50` of `57` **[MEASURED]** PRD requirements (`100%` **[MEASURED]** of automated-test requirements) have passing tests across `136` **[MEASURED]** pytest cases (`missing tests: none`).

## Stop conditions (when we stop or pivot)
- Fewer than `40%` **[ASSUMED]** of pilot questions get a correct cited answer after `2` rounds **[ASSUMED]** of document and retrieval fixes.
- Any cross-tenant or cross-department access leak occurs that cannot be reproduced, blocked, and covered by an automated regression test.
- Monthly LLM and hosting cost exceeds the estimated value of staff time saved over `1` billing month **[ASSUMED]**.

## Three reasons the idea could fail
1. **Stale or contradictory policy docs:** Even perfect retrieval and citations fail if HR/Finance documents are outdated or contradict each other.
2. **Low employee trust or bypass:** If early answers miss edge cases or feel vague, staff will go back to messaging HR/IT directly instead of using PolicyDesk.
3. **Hidden cost or maintenance burden:** Live LLM costs, keeping documents synced, and handling false "not found" tickets could cost more effort than a curated FAQ.

## Interview plan (target: `5` staff members **[ASSUMED]**)
Record each interviewee's answers separately and replace every **[ASSUMED]** figure above with **[MEASURED]** findings:
1. Tell me about the last time you looked for a company rule. What did you do first, and how many minutes **[ASSUMED]** did it take?
2. How did you verify the answer was current and accurate?
3. What would make you distrust an automated answer—or prefer raising a ticket instead?
4. For support staff: roughly how many repeat policy questions do you handle per week?
5. For administrators: what access-control or cost failure would make you shut the tool off immediately?
