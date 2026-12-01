# Engineering Recall | a system as a laboratory

Active practice for experienced full-stack/backend engineers. This track is separate from lecture IDs, course examinations and realistic Interview Lab simulations. It does not replace them. The book is a reference library; Offscreen RPG is a living, evolving collection of specimens, not a production certification or the boundary of the curriculum.

## Start a session

Ask ChatGPT to run Engineering Recall, one topic at a time. Read this protocol and the selected topic in `topics.csv` (including depth and prerequisites), and use `domains.csv` for candidate Offscreen RPG navigation. For source inspection, resolve actual repository, branch and full SHA; read current applicable instructions and follow relevant contract, implementation, tests and proof. Recheck source on every new specimen. Domain routes are orientation links, not assertions that every mechanism is implemented. An absent mechanism is a valid design exercise; do not describe it as working code. No provider calls, deployments, destructive actions or changes to the laboratory are implied by study.

## Discovery Mode and illustrated reference cards

When the learner asks for Discovery Mode, warm-up, visual TLDRs or illustrated cards, use the reference-first mode instead of the cold-recall session below. Read the current canonical `topics.csv`, [visual index](CARDS.md), `cards.csv` and the selected student's [discovery progress](../students/dskul/discovery.md) and [session handoff](../students/dskul/discovery-plan.md). The reference index is shared; discovery history is student-specific. The current checked-in discovery history is intentionally public, limited to dates and canonical topic IDs; never publish cold scores or private notes through this track.

- Prefer unvisited L1 topics across domains before going deeper. For a substantial competency, discuss intuitive diagrams, examples, trade-offs and failure paths before generating the final illustrations. For straightforward material, the learner can request a card directly. Follow actual catalogue scope; defer advanced details to their own competencies. Read source only when requested/needed, and distinguish hypothetical examples from source evidence.
- Use the exact canonical topic ID and depth in every image header. One topic may have multiple numbered pages; use `TOPIC-ID.png` or `TOPIC-ID-p01.png`, `TOPIC-ID-p02.png`, etc., in [`study pics/`](../../study%20pics/). Use `DOMAIN-OVERVIEW.png` for supplementary domain maps, not new competency IDs. Confirm the rendering matches the intended topic before indexing it; preserve incorrect/superseded images only as clearly classified non-current assets. Existing irregular filenames have explicit migration exceptions; do not introduce new ones.
- `cards.csv` owns the asset mapping, not the catalogue or assessment ledger. `kind=card` means a current reference with complete numbered parts, not certified correctness or mastery. `overview`, `draft`, `superseded` are excluded from competency card coverage. `topic_id` is canonical except for overview rows (empty); `domain` must match the topic or identify the overview. `part`/`parts` are positive integers for current cards only. `legacy_name=yes` is reserved for the initial migration and requires a note. All PNGs in the image folder must be indexed exactly once. Existing image bytes and names were preserved during bootstrap.
- Append one `at,topic_id` row to the student's `discovery.csv` only after a genuine first-pass exploration confirmed in the session. A revision, additional image or deeper discussion of the same competency does not create another discovery event. Do not equate image existence with exploration. The first-pass discovery ledger is independent of the private `recall.local.jsonl`, lecture and exam ledgers; no synthetic assessment, confidence, due date or mastery unlock is permitted.
- After importing pictures or recording discovery, update the manifest/history and regenerate the indexes before committing. Keep the image, metadata and generated links together in the same commit when possible. Use:

```bash
python3 book/engineering-recall/cards.py render
python3 book/engineering-recall/cards.py validate
python3 book/engineering-recall/cards.py status
python3 -m unittest discover -s book/engineering-recall -p 'test_*.py'
```

`CARDS.md` and the student's `discovery.md` are generated views. `validate` detects orphan images, invalid topic references, incomplete page sets, duplicate discovery IDs and stale generated indexes. It checks paths and metadata, not visual/technical truth inside pixels. The catalogue's cold-assessment rules and hard gates below remain unchanged. Do not show the reference card before a cold assessment.

## Cold assessment session

### Approximately 30 minutes per new competency

1. **Cold recall (3–5 min):** ask one scenario question without showing its answer or source. Allow a genuine attempt or an honest “I don't know.” If the seed is familiar, generate a different scenario testing the same competency. Record the quality of the independent attempt, not the quality of subsequent assisted answers.
2. **Mechanism (5–7 min):** give concise feedback; draw a timeline, state machine, request path or interleaving. Explain the problem, invariant, implementation choices and trade-off. Do not recite a full lecture.
3. **Specimen (8–12 min):** inspect a small current contract/source/test/evidence slice, with exact commit and path/line or symbol references. Ask the learner to predict behavior before revealing the next piece. Identify what is observed, inferred, selected or unproved. If the code is absent, use a small illustrative example or hypothetical case instead.
4. **Transfer (5–7 min):** change one constraint (e.g. crash before ACK, lost response, two tenants, stale worker). Ask the learner to predict or design the correction. Correct immediately, and give a compact interview-ready summary only after they have tried.
5. **Receipt (1 min):** report topic ID, observed cold score, optional learner-reported confidence, the important misconception and one suggested next action. Warm retests can show learning, but do not inflate cold score. A later cold attempt may improve it.

Already-fluent topics may take just 3–5 minutes. An unknown topic can take longer or be paused; do not pretend a timer proves mastery. A mock interview remains a separate mode with its existing protocol. Apply and mock in parallel; the catalogue is not a hiring gate.

## Catalogue

`topics.csv` is the canonical topic inventory: stable ID, domain, priority, competency, unspoiled cold-question seed, `depth`, `interview_relevance` and semicolon-separated `prerequisites`. `domains.csv` gives domain labels and candidate source-navigation routes. `core` means useful default practice, not a requirement to finish every row before applying. `extension` is optional/selectable based on role or interest. IDs are append-only and must not be reassigned to a new meaning. Split/merge only with explicit successor mapping and ledger compatibility. Use the existing curriculum and engineering decision map for more theory; do not duplicate lecture manuscripts or register these rows as lectures.

One row should test one independently explainable mechanism, its important failure path and mitigation/trade-off. If a conversation consistently needs multiple separate lessons, split the row. If two rows test identical recall, merge deliberately. This is a practical inventory, not an exhaustive taxonomy of all computing or employer questions. Add missing competencies based on interview feedback and demonstrated gaps. DSA, framework-specific trivia and specialized platform topics can expand when warranted.

### Knowledge iceberg (foundation-first, v2)

| Depth | Meaning | Automatic policy |
| --- | --- | --- |
| L1 | Foundational concepts and basic guarantees a generalist must explain | Core; first across every domain |
| L2 | Common mechanisms and everyday production failure handling | Core or extension; L1 gates apply |
| L3 | Cross-mechanism failure modes and advanced trade-offs | Core or extension; L1 and L2 gates apply |
| L4 | Specialized implementation internals and deep design problems | Extension only; all lower gates apply |

`depth` describes the competency's conceptual depth, not question difficulty or employer frequency. `interview_relevance` (`high`, `medium`, `low`) is an independently curated heuristic for practical European senior full-stack/backend interviews, not a measured frequency. Priority determines whether the topic belongs in default practice; L1 must be core, L4 must be extension. Each domain must have a core foundation. The 243 v1 identities are retained; two high-relevance foundational extensions (RUN-14 complexity/data structures, FE-15 React identity/keys) are now core. Seventeen optional L4 competencies (one per domain) illustrate specialist depth without crowding the default queue. These classifications are editable teaching decisions, not immutable facts.

Every L2–L4 row names at least one relevant lower-depth prerequisite; L1 has none. Prerequisites must exist, be distinct and point strictly downward (so cycles are impossible). Core may not depend on extensions. Validate after editing. The prerequisites are a conservative teaching map, not a claim that no other conceptual dependencies exist.

**Cold assessment scope:** score only the selected competency at its recorded depth. Deeper follow-up questions may diagnose a different gap, but must not reduce the foundation score merely because the learner does not know the advanced mechanism. For TXN-01, assess ACID and transaction boundaries; isolation anomalies, idempotency and uncertain external outcomes belong to their own competencies. Do not silently score them, record synthetic mastery, or expose answers before the learner attempts the question.

## Assessment and spaced retrieval

| Cold score | Observed performance | Next review (days) |
| --- | --- | --- |
| 0 | Cannot explain the mechanism or has a fundamental misconception | 1 |
| 1 | Recognizes terms but needs substantial prompting | 3 |
| 2 | Mostly correct mechanism; misses an important edge case or trade-off | 7 |
| 3 | Independent, technically sound explanation with failure reasoning | 21, then 45, then 90 after successive strong recalls on distinct days |

A lower score resets the strong streak. Optional self-reported confidence is 1–5, and 1–2 caps the next interval at 7 days; confident wrong answers still receive the low observed score. Same-day repetition does not grow the streak. Treat the schedule as a transparent starting heuristic, not a validated memory model. Review variants, not memorized question strings.

### Automatic selection: hard breadth and mastery gates

1. A strong assessment is an independent score of 3 with confidence 3–5 if supplied. Missing confidence is neutral (not a claim of self-confidence); a score of 3 with confidence 1–2 is not strong for unlocking. Scores 0–1 are weak regardless of reported confidence.
2. Before any L2+ automatic selection (new or due), **each lower core layer** must have 100% assessed, no score below 2, and at least 80% strong. The same test applies to each lower core layer in the candidate's own domain. Empty local layers impose no gate. Every direct and transitive prerequisite must have a strong latest assessment. Optional rows are not part of global/core breadth denominators. A manual deep attempt cannot unlock an unmet foundation.
3. Among eligible unseen and due topics, choose the **lowest available depth only**; a batch never mixes depths or assumes the learner will pass a question that has not been answered. Shallower due reviews win over deeper fresh or due topics, regardless of relevance. If the remaining shallow weaknesses are cooling down and gates are closed, return fewer topics or an empty result, not a deeper fallback. Re-run `next` after each assessment for best adaptation.
4. Within that depth, select up to two due reviews followed by one unseen topic where available. Prioritize core due reviews, then lower scores, non-strong answers, earlier due dates and relevance. Unseen topics prefer core, rotate across less-assessed domains within the selected depth, then prefer higher relevance and stable tie-breaks. Do not automatically revisit topics before their due date. A later poor assessment can re-close the gates.
5. `--domain` narrows candidates, not global prerequisites. `--extension` opts in to optional rows but never bypasses depth or prerequisite gates. An explicitly requested manual topic remains permitted for curiosity or targeted interviews; record its real result, but do not grant any prerequisite mastery or change automatic policy. Job applications and mocks are not gated by this scheduler.

The 80% threshold is an initial policy choice: strict coverage of the upper layer, allowance for some score-2 or low-confidence answers, and no fundamental misconceptions before deepening. It is not a psychometrically validated threshold. `status` reports assessed/strong/weak/due counts by core layer and strong/total by domain and layer, with optional rows separate. Latest scores are recall evidence, not proof of permanent retention; overdue topics retain their last assessment and receive scheduling priority. The ledger schema and existing records are unchanged.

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

ChatGPT may not see uncommitted/local ledger files or be able to write to the checkout. Run `next` locally and paste its JSON into a fresh chat, or upload the private ledger when you want the agent to compute selections from the full state. Use the scheduler result instead of inventing a next topic. The agent gives an exact `record` command after each attempt; the learner/custodian applies it. Do not claim a result was persisted until it was actually written. If durable cross-chat automatic access is desired, move the ledger to an explicitly authorized private shared location; do not silently publish scores in this public repository.

Cold-start prompt: “Run Engineering Recall from DenisSkulovic/the-modern-software-engineer. Read book/engineering-recall/README.md, the selected catalogue row and domain route. Use Offscreen RPG only after my cold answer; resolve actual branch/HEAD, obey its instructions, inspect current source and evidence. Ask one question and wait. At the end issue the assessment receipt and record command. Here is my `next` output: …”
