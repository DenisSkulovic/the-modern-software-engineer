# Engineering Recall | a system as a laboratory

Active practice for experienced full-stack/backend engineers. This track is separate from lecture IDs, course examinations and realistic Interview Lab simulations. It does not replace them. The book is a reference library; Offscreen RPG is a living, evolving collection of specimens, not a production certification or the boundary of the curriculum.

## Start a session

Ask ChatGPT to run Engineering Recall, one topic at a time. Read this protocol and the selected topic in `topics.csv`, and use `domains.csv` for candidate Offscreen RPG navigation. For source inspection, resolve actual repository, branch and full SHA; read current applicable instructions and follow relevant contract, implementation, tests and proof. Recheck source on every new specimen. Domain routes are orientation links, not assertions that every mechanism is implemented. An absent mechanism is a valid design exercise; do not describe it as working code. No provider calls, deployments, destructive actions or changes to the laboratory are implied by study.

### Approximately 30 minutes per new competency

1. **Cold recall (3–5 min):** ask one scenario question without showing its answer or source. Allow a genuine attempt or an honest “I don't know.” If the seed is familiar, generate a different scenario testing the same competency. Record the quality of the independent attempt, not the quality of subsequent assisted answers.
2. **Mechanism (5–7 min):** give concise feedback; draw a timeline, state machine, request path or interleaving. Explain the problem, invariant, implementation choices and trade-off. Do not recite a full lecture.
3. **Specimen (8–12 min):** inspect a small current contract/source/test/evidence slice, with exact commit and path/line or symbol references. Ask the learner to predict behavior before revealing the next piece. Identify what is observed, inferred, selected or unproved. If the code is absent, use a small illustrative example or hypothetical case instead.
4. **Transfer (5–7 min):** change one constraint (e.g. crash before ACK, lost response, two tenants, stale worker). Ask the learner to predict or design the correction. Correct immediately, and give a compact interview-ready summary only after they have tried.
5. **Receipt (1 min):** report topic ID, observed cold score, optional learner-reported confidence, the important misconception and one suggested next action. Warm retests can show learning, but do not inflate cold score. A later cold attempt may improve it.

Already-fluent topics may take just 3–5 minutes. An unknown topic can take longer or be paused; do not pretend a timer proves mastery. A mock interview remains a separate mode with its existing protocol. Apply and mock in parallel; the catalogue is not a hiring gate.

## Catalogue

`topics.csv` is the canonical topic inventory: stable ID, domain, priority, competency and an unspoiled cold-question seed. `domains.csv` gives domain labels and candidate source-navigation routes. `core` means useful default practice, not a requirement to finish every row before applying. `extension` is optional/selectable based on role or interest. IDs are append-only and must not be reassigned to a new meaning. Split/merge only with explicit successor mapping and ledger compatibility. Use the existing curriculum and engineering decision map for more theory; do not duplicate lecture manuscripts or register these rows as lectures.

One row should test one independently explainable mechanism, its important failure path and mitigation/trade-off. If a conversation consistently needs multiple separate lessons, split the row. If two rows test identical recall, merge deliberately. This is a v1 practical inventory, not an exhaustive taxonomy of all computing or employer questions. Add missing competencies based on interview feedback and demonstrated gaps. DSA, framework-specific trivia and specialized platform topics can expand when warranted.

## Assessment and spaced retrieval

| Cold score | Observed performance | Next review (days) |
| --- | --- | --- |
| 0 | Cannot explain the mechanism or has a fundamental misconception | 1 |
| 1 | Recognizes terms but needs substantial prompting | 3 |
| 2 | Mostly correct mechanism; misses an important edge case or trade-off | 7 |
| 3 | Independent, technically sound explanation with failure reasoning | 21, then 45, then 90 after successive strong recalls on distinct days |

A lower score resets the strong streak. Optional self-reported confidence is 1–5, and 1–2 caps the next interval at 7 days; confident wrong answers still receive the low observed score. Same-day repetition does not grow the streak. Treat the schedule as a transparent starting heuristic, not a validated memory model. Review variants, not memorized question strings. Unseen topics are rotated across domains. With three selections, up to two due reviews precede one unseen core topic when available. Due topics with low scores come first; topics not due are not selected automatically. Extension topics are opt-in. The learner may always request a specific topic manually.

## Local CLI

From the learning repository root (Python 3, no dependencies):

```bash
python3 book/engineering-recall/recall.py validate
python3 book/engineering-recall/recall.py next --count 3
python3 book/engineering-recall/recall.py next --domain TXN --count 1
python3 book/engineering-recall/recall.py record TXN-03 2 --confidence 3
python3 book/engineering-recall/recall.py status
python3 -m unittest discover -s book/engineering-recall -p 'test_*.py'
```

The `record` line is an example, not a recorded result. Only run it after the learner actually answers and the score is agreed. `--student` and `--ledger` are global options placed before the subcommand. The default ledger is `book/students/dskul/recall.local.jsonl`, ignored by Git. It stores only the date, topic ID, cold score and optional confidence. No answer transcripts, secrets, employer details or personal notes are persisted by this tool. It is an append-only, single-user local file, not a concurrent service or a hosted application. Use one writer at a time; back up privately. An explicit alternative ledger path may be used, but the repository is public: do not commit personal assessment history unless explicitly intended. Keep the existing lecture and exam ledgers independent.

### ChatGPT continuity

ChatGPT may not see uncommitted/local ledger files or be able to write to the checkout. Run `next` locally and paste its JSON into a fresh chat, or upload the private ledger when you want the agent to compute selections from the full state. The agent gives an exact `record` command after each attempt; the learner/custodian applies it. Do not claim a result was persisted until it was actually written. If durable cross-chat automatic access is desired, move the ledger to an explicitly authorized private shared location; do not silently publish scores in this public repository.

Cold-start prompt: “Run Engineering Recall from DenisSkulovic/the-modern-software-engineer. Read book/engineering-recall/README.md, the selected catalogue row and domain route. Use Offscreen RPG only after my cold answer; resolve actual branch/HEAD, obey its instructions, inspect current source and evidence. Ask one question and wait. At the end issue the assessment receipt and record command. Here is my `next` output: …”
