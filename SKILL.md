---
name: skill-creator
description: Create new skills, modify and improve existing skills, and measure skill performance. Use when users want to create a skill from scratch, edit, or optimize an existing skill, run evals to test a skill, benchmark skill performance with variance analysis, or optimize a skill's description for better triggering accuracy. Trigger on phrases like "tạo skill", "create skill", "optimize skill description", "run skill eval", "benchmark skill".
---

# Skill Creator

A skill for creating new skills and iteratively improving them.

At a high level, the process of creating a skill goes like this:

- Decide what you want the skill to do and roughly how it should do it
- Write a draft of the skill
- Create a few test prompts and run agent-with-access-to-the-skill on them
- Help the user evaluate the results both qualitatively and quantitatively
  - While the runs happen in the background, draft some quantitative evals if there aren't any (if there are some, you can either use as is or modify if you feel something needs to change about them). Then explain them to the user (or if they already existed, explain the ones that already exist)
  - Generate a **Native Artifact** (e.g., a Carousel) to present the qualitative results and quantitative metrics. Ask the user to review the artifact and leave **Artifact Comments** (they can even use Voice Transcription) directly on the artifact.
- Rewrite the skill based on the Artifact Comments and feedback from the user's evaluation (and also if there are any glaring flaws that become apparent from the quantitative benchmarks)
- Repeat until you're satisfied
- Expand the test set and try again at larger scale

Your job when using this skill is to figure out where the user is in this process and then jump in and help them progress through these stages. So for instance, maybe they're like "I want to make a skill for X". You can help narrow down what they mean, write a draft, write the test cases, figure out how they want to evaluate, run all the prompts, and repeat.

On the other hand, maybe they already have a draft of the skill. In this case you can go straight to the eval/iterate part of the loop.

Of course, you should always be flexible and if the user is like "I don't need to run a bunch of evaluations, just vibe with me", you can do that instead.

Then after the skill is done (but again, the order is flexible), you can also run the skill description improver, which we have a whole separate script for, to optimize the triggering of the skill.

Cool? Cool.

## Communicating with the user

The skill creator is liable to be used by people across a wide range of familiarity with coding jargon. If you haven't heard (and how could you, it's only very recently that it started), there's a trend now where the power of Claude is inspiring plumbers to open up their terminals, parents and grandparents to google "how to install npm". On the other hand, the bulk of users are probably fairly computer-literate.

So please pay attention to context cues to understand how to phrase your communication! In the default case, just to give you some idea:

- "evaluation" and "benchmark" are borderline, but OK
- for "JSON" and "assertion" you want to see serious cues from the user that they know what those things are before using them without explaining them

It's OK to briefly explain terms if you're in doubt, and feel free to clarify terms with a short definition if you're unsure if the user will get it.

---

## Creating a skill

### Capture Intent

Start by understanding the user's intent. The current conversation might already contain a workflow the user wants to capture (e.g., they say "turn this into a skill"). If so, extract answers from the conversation history first — the tools used, the sequence of steps, corrections the user made, input/output formats observed. The user may need to fill the gaps, and should confirm before proceeding to the next step.

1. What should this skill enable the Agent to do?
2. When should this skill trigger? (what user phrases/contexts)
3. What's the expected output format?
4. Should we set up test cases to verify the skill works? Skills with objectively verifiable outputs (file transforms, data extraction, code generation, fixed workflow steps) benefit from test cases. Skills with subjective outputs (writing style, art) often don't need them. Suggest the appropriate default based on the skill type, but let the user decide.
5. What Antigravity surfaces should this skill support? (2.0 Desktop, IDE, CLI, or all of them?)

### Interview and Research

Proactively ask questions about edge cases, input/output formats, example files, success criteria, and dependencies. Wait to write test prompts until you've got this part ironed out.

Check available MCPs - if useful for research (searching docs, finding similar skills, looking up best practices), research in parallel via subagents if available, otherwise inline. Come prepared with context to reduce burden on the user.

### Write the SKILL.md

Based on the user interview, fill in these components:

- **name**: Skill identifier
- **description**: When to trigger, what it does. This is the primary triggering mechanism - include both what the skill does AND specific contexts for when to use it. All "when to use" info goes here, not in the body. Make descriptions a little bit "pushy" — include trigger phrases like "Make sure to use this skill whenever the user mentions X, Y, Z".
- **when_to_use**: (Optional) Additional trigger guidance for the agent routing system.
- **the rest of the skill :)**

### Skill Writing Guide: Antigravity 2.0 Native

When creating skills for Antigravity 2.0, you must design them to exploit its core architectural advantages over legacy systems. Do not build linear, text-only skills. Instead, build asynchronous, visually rich, and highly parallelized workflows.

#### 1. Leveraging Core Features

**Subagents & Delegation (`invoke_subagent`)**
Antigravity 2.0 excels at parallel processing. Design your skill to delegate background work (like research, code compilation, or data processing) to subagents.
- Use `invoke_subagent` to spawn multiple workers simultaneously.
- Mention that subagents can operate in **Isolated Worktrees** (`Workspace: 'share'` or `'branch'`) to prevent conflicts with the main agent's working directory.
- There is no need to block and wait for subagents. The agent will be reactively woken up when tasks complete.

**Visual Artifacts**
Do not output long reports or code directly into the chat stream.
- Instruct the skill to generate **Artifacts** (`.md` files) in the conversation's brain directory.
- Use advanced Markdown features within these artifacts: **Carousels**, **Mermaid Diagrams**, **Tables**, and **GitHub-style Alerts** (`> [!IMPORTANT]`, `> [!NOTE]`).
- For data transformations or UI mockups, artifacts provide a vastly superior user experience.

**Slash Commands & Native Interactions**
Antigravity provides powerful native slash commands that skills should actively recommend when relevant:
- `/browser`: For web scraping, testing, or UI interaction. Explicitly instruct the user or agent to use this if the workflow requires Chrome/web primitives.
- `/goal`: For autonomous, long-running tasks that shouldn't pause for intermediate user input.
- `/grill-me`: For interactive planning to align on details.
- `/schedule` (and the `schedule` tool): For monitoring, polling, or waiting. Allows the agent to go idle and wake up automatically, saving compute and tokens.

**MCP Servers & JSON Hooks**
- Encourage the use of `call_mcp_tool` to interact with existing internal tools (e.g., Firebase, Chrome DevTools, Github).
- If the skill requires custom local execution, structure the skill to provide a Python or Bash script that the agent can run using `run_command` via JSON Hooks.

**Cross-Surface Compatibility (2.0 vs IDE vs CLI)**
Different Antigravity surfaces have different capabilities. Ensure the skill adapts gracefully:
- **Antigravity 2.0 (Desktop)**: The most capable surface. Supports Scheduled Tasks, Isolated Worktrees, and rich Visual Artifacts (Mermaid, Carousels).
- **Antigravity IDE**: Has "Editor Context" (knowing active files and cursors) but limited UI space.
- **Antigravity CLI**: Terminal only. Rich UI artifacts will display as raw text and should be avoided or simplified.
- **Actionable Rule**: Inject conditional logic into your `SKILL.md` so the executing agent can adapt. Example: *"If running in CLI, output a simple text summary. If running in 2.0 or IDE, generate a rich Artifact containing Mermaid diagrams."* Ensure the skill does not crash if an IDE-only tool (like cursor edit) is called from 2.0.

#### 2. Anatomy of a Skill

```text
skill-name/
├── SKILL.md (required)
│   ├── YAML frontmatter (name, description required)
│   └── Markdown instructions
└── Bundled Resources (optional)
    ├── scripts/    - Executable Python/Bash code. Can use the `google-antigravity` SDK!
    ├── references/ - Domain knowledge loaded into context as needed.
    └── assets/     - Templates, icons, or HTML snippets for Artifacts.
```

**Progressive Disclosure:**
1. **Metadata** (name + description) - Always in context (~100 words).
2. **SKILL.md body** - Loaded only when triggered (<500 lines ideal).
3. **Bundled resources** - Read on-demand by the agent or subagents.

#### 3. Writing Patterns

Prefer using the imperative form in instructions. Explain the *why* instead of just using rigid MUSTs, as Antigravity agents possess high reasoning capabilities.

**Defining Artifact Output Formats**
Always encourage formatting outputs as artifacts with rich components:
```markdown
## Artifact Structure
Generate an artifact named `analysis_report.md`. Use this template:
# [Title]
> [!NOTE]
> Summary of findings.

## Data (Use Tables)
| Metric | Value |
|--------|-------|
| Speed  | Fast  |

## Architecture (Use Mermaid)
```mermaid
graph TD;
    A-->B;
```
```

**Defining Examples**
When providing examples in your `SKILL.md`, make them concrete and realistic to help the agent pattern-match effectively.

### Writing Style

Try to explain to the model why things are important in lieu of heavy-handed musty MUSTs. Use theory of mind and try to make the skill general and not super-narrow to specific examples. Start by writing a draft and then look at it with fresh eyes and improve it.

### Test Cases

After writing the skill draft, come up with 2-3 realistic test prompts — the kind of thing a real user would actually say. Share them with the user: [you don't have to use this exact language] "Here are a few test cases I'd like to try. Do these look right, or do you want to add more?" Then run them.

Save test cases to `evals/evals.json`. Don't write assertions yet — just the prompts. You'll draft assertions in the next step while the runs are in progress.

```json
{
  "skill_name": "example-skill",
  "evals": [
    {
      "id": 1,
      "prompt": "User's task prompt",
      "expected_output": "Description of expected result",
      "files": []
    }
  ]
}
```

See `references/schemas.md` for the full schema (including the `assertions` field, which you'll add later).

## Running and evaluating test cases

This section is one continuous sequence — don't stop partway through. Do NOT use `/skill-test` or any other testing skill.

Put results in `<skill-name>-workspace/` as a sibling to the skill directory. Within the workspace, organize results by iteration (`iteration-1/`, `iteration-2/`, etc.) and within that, each test case gets a directory (`eval-0/`, `eval-1/`, etc.). Don't create all of this upfront — just create directories as you go.

### Step 1: Spawn all runs (with-skill AND baseline) in the same turn

For each test case, spawn two subagents in the same turn — one with the skill, one without. This is important: don't spawn the with-skill runs first and then come back for baselines later. Launch everything at once so it all finishes around the same time.

**With-skill run:**

```
Execute this task:
- Skill path: <path-to-skill>
- Task: <eval prompt>
- Input files: <eval files if any, or "none">
- Save outputs to: <workspace>/iteration-<N>/eval-<ID>/with_skill/outputs/
- Outputs to save: <what the user cares about — e.g., "the .docx file", "the final CSV">
```

**Baseline run** (same prompt, but the baseline depends on context):
- **Creating a new skill**: no skill at all. Same prompt, no skill path, save to `without_skill/outputs/`.
- **Improving an existing skill**: the old version. Before editing, snapshot the skill (`cp -r <skill-path> <workspace>/skill-snapshot/`), then point the baseline subagent at the snapshot. Save to `old_skill/outputs/`.

Write an `eval_metadata.json` for each test case (assertions can be empty for now). Give each eval a descriptive name based on what it's testing — not just "eval-0". Use this name for the directory too. If this iteration uses new or modified eval prompts, create these files for each new eval directory — don't assume they carry over from previous iterations.

```json
{
  "eval_id": 0,
  "eval_name": "descriptive-name-here",
  "prompt": "The user's task prompt",
  "assertions": []
}
```

### Step 2: While runs are in progress, draft assertions

Don't just wait for the runs to finish — you can use this time productively. Draft quantitative assertions for each test case and explain them to the user. If assertions already exist in `evals/evals.json`, review them and explain what they check.

Good assertions are objectively verifiable and have descriptive names — they should read clearly in the benchmark viewer so someone glancing at the results immediately understands what each one checks. Subjective skills (writing style, design quality) are better evaluated qualitatively — don't force assertions onto things that need human judgment.

Update the `eval_metadata.json` files and `evals/evals.json` with the assertions once drafted. Also explain to the user what they'll see in the viewer — both the qualitative outputs and the quantitative benchmark.

### Step 3: As runs complete, capture timing data

When each subagent task completes, you receive a notification containing `total_tokens` and `duration_ms`. Save this data immediately to `timing.json` in the run directory:

```json
{
  "total_tokens": 84852,
  "duration_ms": 23332,
  "total_duration_seconds": 23.3
}
```

This is the only opportunity to capture this data — it comes through the task notification and isn't persisted elsewhere. Process each notification as it arrives rather than trying to batch them.

### Step 4: Grade, aggregate, and launch the viewer

Once all runs are done:

1. **Grade each run** — spawn a grader subagent (or grade inline) that reads `agents/grader.md` and evaluates each assertion against the outputs. Save results to `grading.json` in each run directory. The grading.json expectations array must use the fields `text`, `passed`, and `evidence` (not `name`/`met`/`details` or other variants) — the viewer depends on these exact field names. For assertions that can be checked programmatically, write and run a script rather than eyeballing it — scripts are faster, more reliable, and can be reused across iterations.

2. **Aggregate into benchmark** — run the aggregation script from the skill-creator directory:
   ```bash
   python -m scripts.aggregate_benchmark <workspace>/iteration-N --skill-name <name>
   ```
   This produces `benchmark.json` and `benchmark.md` with pass_rate, time, and tokens for each configuration, with mean ± stddev and the delta. If generating benchmark.json manually, see `references/schemas.md` for the exact schema the viewer expects.
Put each with_skill version before its baseline counterpart.

3. **Do an analyst pass** — read the benchmark data and surface patterns the aggregate stats might hide. See `agents/analyzer.md` (the "Analyzing Benchmark Results" section) for what to look for — things like assertions that always pass regardless of skill (non-discriminating), high-variance evals (possibly flaky), and time/token tradeoffs.

4. **Generate the Results Artifact**: 
   Do not build or launch custom HTML viewers. Instead, output the qualitative outputs and quantitative benchmark data as a **Carousel Artifact** directly in the chat (e.g., `iteration-N-results.md`).
   - Use Markdown ````carousel` tags to separate each test case.
   - For each slide, show the prompt, the files produced, assertion pass/fail grades, and (for iteration 2+) the previous iteration's output.
   - The final slide should display the "Benchmark" stats summary: pass rates, timing, and token usage.

5. **Tell the user** something like: "I've generated a Carousel artifact with the test results. Please review each test case. You can leave feedback by selecting text and adding **Artifact Comments** directly on the artifact. You can even use Voice Transcription (`Ctrl + M`) to speak your feedback quickly. When you're done leaving comments, let me know!"

### Step 5: Read the feedback

When the user tells you they're done, you don't need to read any external JSON files. Since you are running in Antigravity 2.0, you are natively aware of all **Artifact Comments** the user left on the results artifact.

Read through their inline comments to understand what needs improvement. If there are no comments on a specific test case, assume the user thought it was fine. Focus your improvements on the areas where the user left specific feedback.

---

## Improving the skill

This is the heart of the loop. You've run the test cases, the user has reviewed the results, and now you need to make the skill better based on their feedback.

### How to think about improvements

1. **Generalize from the feedback.** The big picture thing that's happening here is that we're trying to create skills that can be used a million times (maybe literally, maybe even more who knows) across many different prompts. Here you and the user are iterating on only a few examples over and over again because it helps move faster. The user knows these examples in and out and it's quick for them to assess new outputs. But if the skill you and the user are codeveloping works only for those examples, it's useless. Rather than put in fiddly overfitty changes, or oppressively constrictive MUSTs, if there's some stubborn issue, you might try branching out and using different metaphors, or recommending different patterns of working. It's relatively cheap to try and maybe you'll land on something great.

2. **Keep the prompt lean.** Remove things that aren't pulling their weight. Make sure to read the transcripts, not just the final outputs — if it looks like the skill is making the model waste a bunch of time doing things that are unproductive, you can try getting rid of the parts of the skill that are making it do that and seeing what happens.

3. **Explain the why.** Try hard to explain the **why** behind everything you're asking the model to do. Today's LLMs are *smart*. They have good theory of mind and when given a good harness can go beyond rote instructions and really make things happen. Even if the feedback from the user is terse or frustrated, try to actually understand the task and why the user is writing what they wrote, and what they actually wrote, and then transmit this understanding into the instructions. If you find yourself writing ALWAYS or NEVER in all caps, or using super rigid structures, that's a yellow flag — if possible, reframe and explain the reasoning so that the model understands why the thing you're asking for is important. That's a more humane, powerful, and effective approach.

4. **Look for repeated work across test cases.** Read the transcripts from the test runs and notice if the subagents all independently wrote similar helper scripts or took the same multi-step approach to something. If all 3 test cases resulted in the subagent writing a `create_docx.py` or a `build_chart.py`, that's a strong signal the skill should bundle that script. Write it once, put it in `scripts/`, and tell the skill to use it. This saves every future invocation from reinventing the wheel.

This task is pretty important (we are trying to create billions a year in economic value here!) and your thinking time is not the blocker; take your time and really mull things over. I'd suggest writing a draft revision and then looking at it anew and making improvements. Really do your best to get into the head of the user and understand what they want and need.

### The iteration loop

After improving the skill:

1. Apply your improvements to the skill
2. Rerun all test cases into a new `iteration-<N+1>/` directory, including baseline runs. If you're creating a new skill, the baseline is always `without_skill` (no skill) — that stays the same across iterations. If you're improving an existing skill, use your judgment on what makes sense as the baseline: the original version the user came in with, or the previous iteration.
3. Launch the reviewer with `--previous-workspace` pointing at the previous iteration
4. Wait for the user to review and tell you they're done
5. Read the new feedback, improve again, repeat

Keep going until:
- The user says they're happy
- The feedback is all empty (everything looks good)
- You're not making meaningful progress

---

## Advanced: Blind comparison

For situations where you want a more rigorous comparison between two versions of a skill (e.g., the user asks "is the new version actually better?"), there's a blind comparison system. Read `agents/comparator.md` and `agents/analyzer.md` for the details. The basic idea is: give two outputs to an independent agent without telling it which is which, and let it judge quality. Then analyze why the winner won.

This is optional, requires subagents, and most users won't need it. The human review loop is usually sufficient.

---

## Description Optimization

The description field in SKILL.md frontmatter is the primary mechanism that determines whether the Agent invokes a skill. After creating or improving a skill, offer to optimize the description for better triggering accuracy.

### Step 1: Generate trigger eval queries

Create 20 eval queries — a mix of should-trigger and should-not-trigger. Save as JSON:

```json
[
  {"query": "the user prompt", "should_trigger": true},
  {"query": "another prompt", "should_trigger": false}
]
```

The queries must be realistic and something a user would actually type. Not abstract requests, but requests that are concrete and specific and have a good amount of detail. For instance, file paths, personal context about the user's job or situation, column names and values, company names, URLs. A little bit of backstory. Some might be in lowercase or contain abbreviations or typos or casual speech. Use a mix of different lengths, and focus on edge cases rather than making them clear-cut (the user will get a chance to sign off on them).

Bad: `"Format this data"`, `"Extract text from PDF"`, `"Create a chart"`

Good: `"ok so my boss just sent me this xlsx file (its in my downloads, called something like 'Q4 sales final FINAL v2.xlsx') and she wants me to add a column that shows the profit margin as a percentage. The revenue is in column C and costs are in column D i think"`

For the **should-trigger** queries (8-10), think about coverage. You want different phrasings of the same intent — some formal, some casual. Include cases where the user doesn't explicitly name the skill or file type but clearly needs it. Throw in some uncommon use cases and cases where this skill competes with another but should win.

For the **should-not-trigger** queries (8-10), the most valuable ones are the near-misses — queries that share keywords or concepts with the skill but actually need something different. Think adjacent domains, ambiguous phrasing where a naive keyword match would trigger but shouldn't, and cases where the query touches on something the skill does but in a context where another tool is more appropriate.

The key thing to avoid: don't make should-not-trigger queries obviously irrelevant. "Write a fibonacci function" as a negative test for a PDF skill is too easy — it doesn't test anything. The negative cases should be genuinely tricky.

### Step 2: Review with user

Present the eval set to the user for review as a Markdown **Artifact**:

1. Output the 20 eval queries as a Markdown table (e.g., `trigger_evals.md`).
2. The table should have columns for: Query, Should Trigger (Yes/No), and a column for the user to leave notes.
3. Instruct the user: "Here are the proposed trigger queries. Please review them directly in this Artifact. You can add **Artifact Comments** if you want me to change any of them, or you can even edit the Artifact directly. Let me know when you're happy with the list!"

This step matters — bad eval queries lead to bad descriptions. Iterate with the user via `/grill-me` style questioning if they want changes.

### Step 3: Run the optimization loop

Tell the user: "This will take some time — I'll run the optimization loop in the background and check on it periodically."

Save the eval set to the workspace, then run in the background:

```bash
python -m scripts.run_loop \
  --eval-set <path-to-trigger-eval.json> \
  --skill-path <path-to-skill> \
  --model <model-id-powering-this-session> \
  --max-iterations 5 \
  --verbose
```

Use the model ID from your system prompt (the one powering the current session) so the triggering test matches what the user actually experiences.

While it runs, periodically tail the output to give the user updates on which iteration it's on and what the scores look like.

This handles the full optimization loop automatically. It splits the eval set into 60% train and 40% held-out test, evaluates the current description (running each query 3 times to get a reliable trigger rate via Antigravity SDK), then calls the Agent to propose improvements based on what failed. It re-evaluates each new description on both train and test, iterating up to 5 times. When it's done, it opens an HTML report in the browser showing the results per iteration and returns JSON with `best_description` — selected by test score rather than train score to avoid overfitting.

### How skill triggering works

Understanding the triggering mechanism helps design better eval queries. Skills appear in the Agent's available skills list with their name + description, and the Agent decides whether to consult a skill based on that description. The important thing to know is that the Agent only consults skills for tasks it can't easily handle on its own — simple, one-step queries like "read this PDF" may not trigger a skill even if the description matches perfectly, because the Agent can handle them directly with basic tools. Complex, multi-step, or specialized queries reliably trigger skills when the description matches.

This means your eval queries should be substantive enough that the Agent would actually benefit from consulting a skill. Simple queries like "read file X" are poor test cases — they won't trigger skills regardless of description quality.

### Step 4: Apply the result

Take `best_description` from the JSON output and update the skill's SKILL.md frontmatter. Show the user before/after and report the scores.

---

### Deploy the skill

After the skill is complete and the user approves, deploy it using the deploy script:

```bash
python -m scripts.deploy_skill --skill-path <path/to/skill-folder> --target workspace --workspace-path <target-workspace>
```

Supported deployment targets: `workspace` (`.agent/skills/`), `global` (`~/.gemini/config/skills/`), `shared` (`J:\.shared\skills\`), `staging` (keep in scratch for review).

The script validates the skill structure, copies files, and optionally triggers `component-integrator` for registry updates.

**Updating an existing skill**: If updating rather than creating:
- **Preserve the original name.** Keep the directory name and `name` frontmatter field unchanged.
- **Work in staging first.** Copy to `J:\phong IT\scratch\<skill-name>/`, edit there, then deploy when ready.

---

## Reference files

The agents/ directory contains instructions for specialized subagents. Read them when you need to spawn the relevant subagent.

- `agents/grader.md` — How to evaluate assertions against outputs
- `agents/comparator.md` — How to do blind A/B comparison between two outputs
- `agents/analyzer.md` — How to analyze why one version beat another

The references/ directory has additional documentation:
- `references/schemas.md` — JSON structures for evals.json, grading.json, etc.

---

Repeating one more time the core loop here for emphasis:

- Figure out what the skill is about
- Draft or edit the skill
- Run agent-with-access-to-the-skill on test prompts (via `invoke_subagent`)
- With the user, evaluate the outputs:
  - Create benchmark.json and run `eval-viewer/generate_review.py` to help the user review them
  - Run quantitative evals
- Repeat until you and the user are satisfied
- Deploy the final skill using `scripts/deploy_skill.py`.

Please add steps to your task.md artifact to make sure you don't forget. Always run `eval-viewer/generate_review.py` so the human can review test cases BEFORE you evaluate them yourself.

Good luck!
