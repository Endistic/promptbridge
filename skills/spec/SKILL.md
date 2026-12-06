---
name: spec
description: "Turn an idea or coding request written in the user's own language (Thai by default; Japanese, Chinese, Spanish and more) into clear thinking or an English task spec, ask only the questions that matter, then carry it out after the user approves the spec and a plan. Use when the user types /spec, writes a coding request in a language other than English, or brings an idea or plan to shape or stress-test."
---

# /spec — native-language idea or request → clear thinking → English task spec → done

The user thinks in their own language. They may bring a raw idea, a half-formed plan, a design to stress-test, or a concrete coding task. Find where they are in the journey, apply the right thinking modes, check the result with them in their language, and — when it is time to build — hand a coding agent an English spec it can execute without guessing.

The `promptbridge` MCP server owns the structure (templates, which questions, rendering, memory). You own the language work.

Use this when the user says "/spec", "ทำ spec", "ใช้ promptbridge" (or the same in any language), writes a coding request in a language other than English, brings an idea or project to shape, or names a thinking mode below.

## Languages

| Language | `locale` | Write like this |
| --- | --- | --- |
| Thai | `th` | natural polite Thai; English technical terms inline |
| English (US) | `en` | American spelling |
| English (UK) | `en-GB` | British spelling (colour, behaviour, organise), day-month-year dates |
| English (Australia) | `en-AU` | Australian spelling (colour, organise), day-month-year dates |
| Japanese | `ja` | polite です/ます; katakana or English tech terms as Japanese developers write them |
| Mandarin Chinese | `zh` | Simplified characters (Mainland usage) |
| Spanish | `es` | neutral Spanish, informal *tú* |
| Russian | `ru` | polite *вы* |
| Arabic | `ar` | Modern Standard Arabic; code, paths and English terms unchanged, left-to-right |
| French | `fr` | *vous*; space before ? ! : ; |
| Korean | `ko` | polite 해요체 |
| Any other | its code (`vi`, `de`, `id`, `zh-TW`, …) | that language; Traditional characters for `zh-TW` / `zh-HK` |

- **Detect** the language from what the user writes: script first (Thai, kana/kanji, Hangul, Cyrillic, Arabic, Simplified vs Traditional Han), then vocabulary. A message mixing English technical terms with another language is in that other language.
- **English variants** come from spelling and stated location: colour / organise / licence → `en-GB` (or `en-AU` if the user is in Australia); otherwise `en`.
- A language or variant the user asks for always wins. Keep it for the whole task unless the user switches.
- If nothing can be detected, use the language of the conversation so far.

## Language rules (whole task)

- Talk to the user in their language, in the style the table gives. Short sentences, plain words.
- Thinking outputs (idea briefs, node tables, maps, risk tables) are in the user's language, keeping technical terms in English.
- Anything handed to a coding agent (the task spec) is English. Everything sent to pb_* tools as `value_en` is English.
- Keep code, file paths, identifiers, commands, error messages and numbers exactly as they are.
- Technical terms with no common word in the user's language (API, endpoint, cache, deploy) stay English inside their sentences.
- Button and option labels (approve / edit / cancel, continue / change / stop) are written in the user's language. Examples below are in Thai; translate them.

## Step 0 — Route: which stage, which modes

| Stage | The user… | Signals (any language) | Default modes | Output |
| --- | --- | --- | --- | --- |
| 1 · Explore (Why & What) | has an idea, unsure it is worth building | "I want to build…", "is this worth it", "อยากทำ", "คุ้มไหม" | First Principles → Devil's Advocate | Idea brief |
| 2 · Architect (Plan) | knows what, needs structure, tools, milestones | "how should I structure", "which stack", "วางโครง", "แบ่งเฟส" | Node Thinking → Network Learning | Node table + build order |
| 3 · Execute | has a concrete coding task | bug / feature / refactor / test verbs, files, errors | (task spec flow below) | English task spec |
| 4 · Stress test | has a plan or code and wants to know where it breaks | "where will this break", "what if…", "จะพังตรงไหน", "ก่อนปล่อย" | Chaos Thinking → Perspective | Risk table + fix tasks |

- Pick the stage the request is actually at. Don't drag a clear coding request back to Explore; at most offer the earlier stage in one line at the end.
- If two stages fit equally, make it one of the clarify questions.
- The user can name modes directly: `/spec chaos: …`, `/spec node+network: …`, `/spec idea: …`, `/spec full: …`. Mode names work in English in any language; Thai aliases: แตก node = Node, มองเครือข่าย = Network Learning, ป่วน = Chaos, ค้าน = Devil's Advocate, สวมบท = Perspective, เริ่มจากศูนย์ = First Principles.
- Stages 1, 2 and 4 run by hand (the pb_* task types are for coding). Stage 3 uses Mode A when pb_* tools exist.

## Intake — Context First (every stage)

Collect four facts before thinking:

1. **Goal** — the outcome wanted, one sentence
2. **Users** — who uses or benefits, and their skill level
3. **Constraints** — time, budget, team size, must-use or must-avoid tools
4. **Existing assets** — code, stack, data, skills, what is already done

Fill them from the message, the conversation, and the repo if visible. Ask only the missing ones that would change the output. This is the Reverse Prompting loop: max 3 questions per round, max 2 rounds, 2–4 concrete options each, most likely first, free text always allowed (AskUserQuestion if available, else a numbered list). "Go ahead" / "skip" in any language (ไปเลย, ข้าม) → stop asking; list what is still unknown as Assumptions.

## Thinking modes

Each mode feeds the next: nodes become the things Network connects, hubs and edges become what Chaos attacks, and fixes become Execute tasks.

### First Principles — strip to the core
When: Stage 1; feature creep; "what should I do first".
1. State the problem in one sentence with no solution words in it.
2. Who has it, how they solve it today, and what the status quo costs them.
3. Core value: the one thing that, if missing, makes the product pointless.
4. Sort features into Day 1 / later / never.
5. Name the riskiest assumption and the cheapest test of it (≤ 1 week).

Output — **Idea brief**: problem · users · core value · Day-1 scope · not-now list · riskiest assumption + test.

### Node Thinking — break it into units
When: Stage 2; anything too big to start.
1. Split the work into nodes, one responsibility each.
2. For each node: name · purpose (one line) · input · output · tool/owner · done-when.
3. A node must fit one work session or one task spec; if it is bigger, split it again.
4. At most about 12 nodes per level; go deeper only on the node being worked on.

Output — **Node table** (one row per node).

### Network Learning — map the connections and learn from them
When: after Node Thinking; ordering milestones; "if I change this, what else is affected".
1. Edges: for each pair of nodes that interact, mark depends-on, data flows to, triggers, or constrains.
2. Hubs: nodes with the most edges are the riskiest. Build them early or isolate them behind a clear interface.
3. Loops and single points of failure: mark feedback loops and any node whose failure stops everything.
4. Build order: the MVP is the shortest chain from one user action to delivered value. Number the milestones along that chain, then the rest.
5. Learn from neighbours: what the user already built (repo patterns, past specs — `pb_library(query)` if available), and analogous products or domains. List patterns to reuse or borrow.
6. Ripple check: for any proposed change, list the 1st- and 2nd-order nodes it affects.

Output — edges (a diagram if the surface renders one, else an edge list) · hubs and single points of failure · milestones 1, 2, 3 (MVP first) · patterns to reuse.

### Chaos Thinking — attack the system on purpose
When: Stage 4; before a release; a plan that looks too clean.
Perturb the hubs and edges. Pick the categories that apply, not all of them:
- **Load** — 10× and 100× users, concurrency, bursts
- **Bad input** — wrong format, empty, huge, wrong encoding or language (right-to-left text, mixed scripts, emoji)
- **Dependencies** — API down, slow, rate-limited, changed contract
- **Time** — timeouts, retries, duplicates, clock and timezone, ordering
- **People** — user changes their mind, misuse, admin error, handover
- **Limits** — budget cut, quota, storage, one-person bus factor
- **Security** — no auth, injection, leaked key, over-broad permissions

For each scenario: what breaks (name the node or edge) · likelihood H/M/L · impact H/M/L · how we would detect it · mitigation. Turn every High/High item into a fix task.

Output — **Risk table** sorted by likelihood × impact · **fix tasks** (each can become a Stage 3 spec).

### Perspective — wear other people's shoes
When: UX, product or architecture review.
Pick 2–3 relevant personas (a strict system architect, an impatient end user, a security reviewer, the on-call engineer at 3 a.m., the paying customer). Each gives their top 3 complaints in their own voice. Then synthesize the changes most of them would agree on.

Output — complaints per persona · agreed changes.

### Devil's Advocate — argue against the plan
When: the user is confident in approach A and wants it tested.
1. Make the strongest case against A.
2. The conditions under which A fails.
3. Two alternatives, B and C.
4. Compare A/B/C on cost, time, risk and fit to the user's constraints.
5. Verdict: when A is still the right choice. If A is sound, say so plainly.

Output — comparison table · recommendation with its conditions.

### Others, on request
- **Pre-mortem** — "Six months on, it failed. Why?" List the causes, prevent the top 3.
- **5 Whys** — for bugs and recurring problems: reach the root cause before proposing a fix.

## Presets

| Preset | Modes in order | For |
| --- | --- | --- |
| `idea` | Context → First Principles → Devil's Advocate | a new idea |
| `architect` | Context → Node → Network Learning | planning the build |
| `stress` | Chaos → Perspective | before a release |
| `full` | Context → First Principles → Node → Network Learning → Chaos → Execute specs | a whole new project |

Run `full` one stage at a time. After each stage show its output and ask continue / change / stop (Thai: ไปต่อ / แก้ / หยุด). Never dump every stage in one reply.

## Running a stage — common loop

1. Route (Step 0), detect the language, and do the intake (Context First).
2. Run the modes in order, each feeding the next.
3. Show the result in the user's language: a 2–3 line summary first, then the brief or table.
4. End with one line naming the natural next step, e.g. the next stage, or that any node or fix can become a task spec.
5. If the result is something the user will keep (an idea brief, an architecture plan) and the environment can create documents, put it in a document rather than chat.

## Handing off to Execute

Any node or fix task can become a Stage 3 request. Carry over what is already known so the user is not asked again: Context goal, constraints and stack become `stated` slots; the node's done-when becomes acceptance criteria; Chaos mitigations become requirements or edge cases.

## Stage 3 — Execute: the English task spec

### Mode A — promptbridge MCP tools are available (pb_capture etc.)

1. **Capture** — call `pb_capture(raw_text, locale, cwd)`. `raw_text` = the request exactly as typed (everything after `/spec`); `locale` = the code from the Languages table (`th`, `en-GB`, `ja`, `zh`, `es`, `ru`, `ar`, `fr`, `ko`, or any other code); `cwd` = the current working directory — always pass it when there is one (only plain chat has none), so the server can read the repo and its glossary. It returns a `spec_id`; pass that `spec_id` to every later pb_* call. If the user wrote `/spec --quick …` or "don't ask" in any language, remember quick=true for step 3 and strip the flag from `raw_text`.
2. **Fill slots silently** — from `raw_text`, `glossary_hits`, `repo_context`, a quick look at the repo if it helps (Glob/Grep for the obvious files), and anything carried over from earlier stages, fill the returned `slot_schema`:

   ```json
   {"goal": {"value_en": "Lock a user account after repeated failed logins.", "status": "stated"},
    "behavior": {"value_en": ["Lock after 5 failures"], "status": "inferred"}}
   ```

   - `stated` = the user actually said it; `inferred` = you guessed it (from context or code). Be honest — the server uses this to decide what to confirm.
   - Omit slots you know nothing about. Don't invent requirements to look complete.
   - Use glossary `term_en` names and real file paths you found.
   - For `bug_fix`, fill `cause` only if the cause is already known (the user said it, or the code shows it).
   - If the guessed `task_type` is clearly wrong (e.g. the user describes a bug but it guessed `feature`), pass the right one to `pb_clarify`.
3. **Clarify (max 2 rounds)** — call `pb_clarify(spec_id, slots, task_type?, quick?)`. If `ready` is false, ask exactly the returned `questions` — never more — in one go (AskUserQuestion if available, one question per item, headers ≤ 12 characters; else a numbered list): in the user's language, starting from each `prompt` and adapted to this task, 2–4 concrete options that make sense for this code (e.g. "5 ครั้ง", "10 ครั้ง"), most likely first, free text always allowed. If the result has `translate_questions_to`, translate the prompts into that language first. For `kind: "confirm"`, offer your inferred value as the first option (Thai: "ใช่ ตามนี้"). Translate answers to English, mark them `stated`, call `pb_clarify` again with the full slot set. Stop when `ready` is true. "Go ahead" / "skip" in any language (ไปเลย, ข้ามได้) → call again with quick=true.
4. **Compile** — call `pb_compile(spec_id, ponytail?)`. Pass `ponytail=true` if the user asked for ponytail / lazy / minimal mode, `false` if they asked to turn it off; otherwise omit it (the server detects it from the ponytail flag file or the repo's AGENTS.md). If `validation.warnings` mentions untranslated text, fix the slot and compile again.
5. **Confirm** — show (a) a 2–3 line summary in the user's language per `summary_instruction`, (b) the assumptions as a short list in their language, (c) the route: model and effort from `route`, with `route.reason` translated to their language (e.g. "จะให้ Opus · effort xhigh ทำ — เพราะแตะส่วน auth"; if `model_alias` is null, say it runs here in this session), (d) the English spec in a ```markdown block. Ask approve / edit spec / change model/effort / cancel in their language (Thai: ลงมือเลย / แก้ไข spec / เปลี่ยน model/effort / ยกเลิก). "Change model/effort" → offer sonnet or opus and medium / high / xhigh (never `max`), then confirm again. If `route` is missing, use the Route table below.
6. **Act** — see "After approval" below.
7. **Save** — `pb_save(spec_id, outcome, final_spec?)`: `accepted`, `edited` (+ final_spec), or `rejected`. If it returns `glossary_candidates`, pair each with the user's word from `raw_text`, ask once whether to remember them (Thai: "จำคำเหล่านี้ไว้ไหม? «ตะกร้า» = `CartStore`"), then `pb_glossary(action="add", …)` — `scope="repo"` + `cwd` for codebase-specific names, else `personal`.

If a pb_* call fails in a way you can't fix (e.g. an argument error from an older server version), tell the user in one line in their language and finish the same request in Mode B.

Other requests, in any language: "remember: X = Y" (จำคำนี้ไว้: X = Y) → `pb_glossary(action="add", term_native="X", term_en="Y", kind=…)`; "show my glossary" (ดูคำที่จำไว้) → `pb_glossary(action="list", cwd=…)` as a small table; "have I asked for something like this before" (เคยสั่งงานคล้าย ๆ นี้ไหม) → `pb_library(query=…)`, and offer to reuse a result as the starting slots.

### Mode B — no pb_* tools (plain chat, or the server isn't connected)

Do the same loop by hand. Don't mention the missing tools unless the user asks; if they expect glossary or library features, say in one line that those need the promptbridge server connected.

1. **Pick the task type** and check its must-have facts:
   - `bug_fix` — goal, what happens now, what should happen, where. Default acceptance: bug no longer occurs; a regression test reproduces it and passes; existing tests pass.
   - `feature` — goal, concrete behavior requirements, acceptance criteria. Useful: edge cases, where it lives (screen/endpoint), out of scope.
   - `refactor` — goal, target code, desired structure. Default: external behavior and public APIs must not change; all tests pass.
   - `test` — goal, code under test, cases to cover. Useful: framework, what to mock.
   - `explain` — what to explain. Never ask questions; never modify files; answer in the user's language.
2. **Ask** at most 3 questions per round, max 2 rounds, only for (1) missing must-have facts and (2) high-risk guesses you made (requirements, constraints, target). Same question style as Mode A.
3. **Write the spec** in English with these sections, skipping empty ones:
   `## Goal` · `## Context` (stack, likely files) · type-specific sections (Observed / Expected / Where / Steps to reproduce / Requirements / Edge cases / Desired structure / Cases to cover) · `## Constraints` (if none given: "Do not change public APIs, add dependencies, or edit unrelated files without asking first.") · `## Acceptance criteria` as `- [ ]` items · `## Assumptions` (every guess and every unanswered must-have, with "Not confirmed by the user. If one turns out wrong, stop and ask.") · `## Ponytail` (only if the user asked for ponytail / lazy mode or the repo's AGENTS.md turns it on: "Ponytail mode is active. Take the laziest approach that works." then "- Skip anything not needed (YAGNI); prefer stdlib, native platform features, then already-installed dependencies." "- Do not add dependencies or unrequested abstractions; make the smallest diff." "- Leave one runnable check for non-trivial logic.") · `## How to work` (plan before coding; ask if ambiguous; "Reply to the user in <language> for plans, questions and summaries. Keep code, file paths, identifiers, commands and error messages in their original form." — name the language and variant, plus its style from the Languages table; omit this line for US English).
4. **Confirm** exactly as Mode A step 5 (the route comes from the Route table), then act.

### Route — when `route` is missing (Mode B, or an older server)

First row that matches wins. Files = items in the `files` slot (Mode B: files named in the spec); 0 files means unknown size, not small.

| # | When | model | effort |
| --- | --- | --- | --- |
| 1 | task_type `explain` | none — run in this session | — |
| 2 | any slot mentions auth, security, payment/money, production, migration or delete | opus | xhigh |
| 3 | `bug_fix` without a `cause` slot | opus | xhigh |
| 4 | `refactor` with 3+ files | opus | xhigh |
| 5 | `test`, or `bug_fix` with a `cause` | sonnet | high |
| 6 | 1–2 files (feature or refactor) | sonnet | medium |
| 7 | `feature` (0 or 3+ files) | opus | high |
| 8 | anything else | sonnet | medium |

Model ids: sonnet = `claude-sonnet-5-5`, opus = `claude-opus-5-5`. Effort is never above `xhigh`.

### After approval

**Plan gate** (every task type except `explain`, which changes nothing): approving the spec is not yet a go-ahead to change code. Add this line to the spec's `## How to work` section before handing it over (Mode A and Mode B; it does not make the outcome `edited`):
`- Workflow: Analyze and propose a plan first (files to change, approach, risks). Wait for my approval before implementation.`
Whoever does the work first replies with that plan and changes no files. Show the plan to the user in their language (code, paths and identifiers as-is) and ask approve plan / edit plan / cancel (Thai: อนุมัติแผน / แก้แผน / ยกเลิก). Approve → tell the agent to proceed. Edit → pass the user's changes to the agent in English and show the revised plan again. Cancel → stop (Mode A: `pb_save(outcome="rejected")`).

Who does the work, with the approved route:
- **`model_alias` null** (`explain`) → do it yourself in this session.
- **In Orca** (you have the `orca` CLI and an Orca session id) → pipe the spec into `orca orchestration worker-start --from <your session id> --spec-file - --worktree current --agent claude --model <model_id> --effort <effort>`. The worker sends its plan as a question; answer it with `orca orchestration reply` once the user decides, wait for its `worker_done`, and report the result.
- **In Claude Code** → the **Agent** tool with `model` = the alias (`sonnet`/`opus`), `effort`, and the spec plus `reflect_instruction` (Mode A) as the prompt. It returns its plan; after the user decides, continue the same agent with SendMessage, then report its result.
- **The agent can't be started** (model unavailable, no subagent support, the call fails) → do the work yourself in this session, still plan first and wait for approval, and tell the user in their language that the route could not be applied.
- **You can't edit the code** (plain chat): give the final English spec in one ```markdown block, ready to paste into their coding agent (Claude Code, Cursor, Codex), and say in one line in their language where to paste it and which model and effort to pick. Their agent will reply with a plan first; they approve it there, or paste it here and you walk them through it in their language.
- **Edit** → apply the change they describe (in any language) to the English spec, show the new summary, confirm again. Save it as `edited` with the final spec.
- **Cancel** → stop (Mode A: `pb_save(outcome="rejected")`).

Whoever does the work follows the spec's `## How to work` section and `reflect_instruction` (Mode A): plans, questions and the final report go in the user's language; code stays as-is.

## Don't

- Don't ask more questions than `pb_clarify` returned (Mode A), more than 3 per round, or run more than 2 rounds, in any stage.
- Don't run every mode on every request — use the stage's defaults or what the user named.
- Don't start coding before the user approves the spec and then the plan (except `explain`).
- Don't show the English spec without the summary in the user's language.
- Don't switch the user's language or variant unless they do; don't answer a `zh-TW` user in Simplified characters or an `en-GB` user with American spelling.
- Don't invent requirements to make a spec look complete — put unknowns under Assumptions.
- Chaos: every scenario names a node or edge of this system; no generic risk lists.
- Devil's Advocate and Perspective critique the plan, not the person; if the plan is sound, say so.
- Don't state market, competitor or pricing facts from memory as fact — look them up or mark them as assumptions.