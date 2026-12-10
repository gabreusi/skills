# Evidence

Read this file only when the user asks why a rule exists or for sources; writing a prompt never needs it.

The sources behind the skill, as researched on 2026-10-08. Each entry gives what was verified, what it implies for prompts, and its limits. "Abstract-level" means only the abstract, the project page or a summary was read, not the full paper.

## Contents
- Local measurements (M1)
- Anthropic guidance (A1 to A9)
- Research papers (R1 to R20)
- Where sources disagree, and how the skill resolves it
- Left out on purpose

## Local measurements

M1. Claude Code transcripts of one project (`~/.claude/projects/<slug>/`), ~60 main sessions and subagents, Opus 5.5 and Sonnet 5.5, measured 2026-10-08. Method: `scripts/calibrate.py`. Context = input + cache read + cache creation tokens of each API call.
- Floor before any tool call: subagents median 71k (68–89k, one outlier at 37k), main sessions median 98k (91–114k) (system prompt, tool schemas, skill listing ~13k, CLAUDE.md, memory).
- Every subagent brief with a token cap overshot it, reaching 119–183% of the cap (median 141%, n=8): 70k became 113–128k, 100k became 139k, 120k became 169k, and 150k became 178–218k. The briefs that also capped tool calls landed closest.
- Per tool call, ~0.69k tokens on top of its result (median growth on calls whose result was under 500 chars, the call itself included; hooks, reminders, thinking, envelope).
- Text: 2.32 chars per token over tool results of 4k chars or more (code, Markdown, Portuguese and English), with bytes ≈ chars.
- A session that hit the usage limit had ~190k of context but ~7M cumulative input tokens: usage scales with calls × context.
- Limits: one machine, one project. Thinking is not visible in transcripts, so it is folded into the per-call figure.
- Re-measured 2026-11-26 with `calibrate.py --record` (log: `calibration-log.jsonl`). alife-critters: subagent floor 82k, main 110k, 0.94k per call, 2.34 chars/token. fabrica-de-shorts: main floor 19k (n=54; why it is so low was not investigated), 0.94k per call, 2.31 chars/token. Per-call cost rose from 0.69k to ~0.94k in both; chars/token held.

## Anthropic guidance

A1. Prompting best practices (all current models). https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- Be clear and direct; treat Claude as "a brilliant but new employee who lacks context". Golden rule: show the prompt to a colleague with minimal context.
- Explaining why an instruction matters lets Claude generalize from it (the text-to-speech ellipses example).
- Examples are "one of the most reliable ways to steer" format, tone and structure; 3 to 5, relevant, diverse, in `<example>` tags.
- XML tags separate instructions, context, examples and input.
- With 20k+ token inputs: put documents at the top and the query at the end; "Queries at the end can improve response quality by up to 30 percent in tests". Ask for relevant quotes first.
- Format control: say what to do rather than what not to do; match prompt style to the desired output.
- "Can you suggest some changes" yields suggestions; imperative phrasing yields edits.
- Newer models are more responsive to the system prompt; "CRITICAL: You MUST use this tool" causes over-triggering; use "Use this tool when...".
- Blocks for over-engineering, test-fitting, hallucination about code, reversibility, parallel tools, subagent over-use.
- Prefill on the last assistant turn returns an error from Claude 4.6 models on; use Structured Outputs or direct instructions.

A2. Best practices for Claude Code. https://code.claude.com/docs/en/best-practices
- "Give Claude a check it can run": the difference "between a session you watch and one you walk away from". Ask for evidence, not assertions.
- Explore, then plan, then code; skip planning when the diff fits in one sentence.
- Specific context: scope the task, point to sources, reference existing patterns, describe the symptom (before/after table).
- CLAUDE.md: keep it short; "Would removing this cause Claude to make mistakes?"; "Bloated CLAUDE.md files cause Claude to ignore your actual instructions"; emphasize one skipped rule only, since "If you emphasize many lines, none of them stands out."
- Hooks are deterministic; CLAUDE.md is advisory.
- After two failed corrections, `/clear` and write a better prompt; "A clean session with a better prompt almost always outperforms a long session with accumulated corrections."
- A reviewer prompted to find gaps "will usually report some, even when the work is sound".

A3. Effective context engineering for AI agents. https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Write system prompts at the "right altitude": between brittle hard-coded logic and vague guidance that assumes shared context.
- Start with a minimal prompt on the best model, then add instructions and examples for observed failures.
- Prefer "diverse, canonical examples" to listing every edge case as a rule.
- Context is "a finite resource with diminishing marginal returns"; recall drops as tokens grow (context rot).
- Subagents return condensed summaries, often 1,000 to 2,000 tokens.

A4. Skill authoring best practices. https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
- "Claude is already very smart": only add what it lacks.
- Degrees of freedom matched to fragility (narrow bridge versus open field).
- Description: third person, what and when, specific key terms; name and description limits.
- SKILL.md under 500 lines; references one level deep; table of contents over 100 lines; consistent terminology; no time-sensitive information; avoid offering many options without a default; evaluations before extensive documentation.

A5. How we built our multi-agent research system. https://www.anthropic.com/engineering/multi-agent-research-system
- Each subagent needs "an objective, an output format, guidance on the tools and sources to use, and clear task boundaries"; vague briefs produced duplicated work.
- Agents misjudge effort; early versions spawned 50 subagents for simple queries; explicit scaling rules fixed it.
- Encoded heuristics rather than rigid rules; broad queries first, then narrow.
- A tool-testing agent that rewrote tool descriptions cut task completion time by 40%.
- Evaluate outcomes, not paths; start with about 20 realistic queries.

A6. Prompting Claude Opus 5.5. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5
- Effort is the main control for thinking; lowering it reduces thinking more reliably than prompt instructions.
- In chat, removing "think carefully" lines made replies start sooner with no clear quality loss.
- Prompts that push the model to reproduce its reasoning in the response may be declined (`reasoning_extraction`).
- A general instruction like "avoid a generic AI look" mostly swaps one default for another; naming the specific patterns works.
- Naming the specific kinds of early stop to avoid reduces them.
- Mark pasted text with tagged blocks so instructions inside it are treated as data.

A7. Prompting Claude Fable 5.1. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-1
- Delivers what was asked and sometimes more; explicit instructions about what to leave out reduced unrequested additions "with no measurable change in task success".
- Can stop to ask permission for work already requested; a block stating the user is not watching reduces this.
- Formats less than earlier models; old anti-formatting rules can now suppress needed structure.
- Responds well to being told what a compaction summary must preserve.

A8. Prompting Claude Sonnet 5.5. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5 (read 2026-11-26; the page carries no date)
- Sonnet 5 prompts "should perform well without changes"; effort levels are recalibrated, and lowering effort cuts thinking more reliably than prompt text.
- Behaviors with prompt fixes: stopping to ask at low/medium effort, unrequested additions at every level, extra review rounds and reviewer subagents at xhigh/max (about a third cheaper at `max` once told to stop, with no quality change), building when only ideas were asked, claiming done without a check at low effort.
- Old restrictive lines now hurt: "only use tools when strictly necessary", "hold all findings for the final response", "don't think".
- Reasoning requests in the response invite `reasoning_extraction` refusals, as with A6.

A9. Multilingual support and the format/enrichment parts of A1, read 2026-11-28. https://platform.claude.com/docs/en/build-with-claude/multilingual-support and A1's URL.
- Global-MMLU zero-shot, Portuguese (Brazil) as a share of English: Fable 5.2 99.4%, Opus 5.5 99.2%, Sonnet 5.5 98.7%, Haiku 5.5 98.1%. "Compare languages within a model, not to rank models."
- For production, "state the target language explicitly" when the answer language matters.
- XML: "Use consistent, descriptive tag names across your prompts"; nest tags for hierarchy; no canonical tag set exists. The prompt's formatting style "might influence Claude's response style".
- Richer output must be asked for: the improved dashboard prompt adds "Include as many relevant features and interactions as possible"; "explicitly request it rather than relying on the model to infer this."
- Implication for the skill: one fixed XML skeleton (consistency, not a magic syntax), English prompts at negligible quality cost, and enrichment done by the prompt writer rather than left to the reader.

## Research papers

R1. Liu et al., "Lost in the Middle: How Language Models Use Long Contexts", TACL 2024 (arXiv 2307.03172). Abstract-level.
- Finding: accuracy is U-shaped over the position of the relevant passage: best at the start or end, worst in the middle; longer inputs lower accuracy further, even for long-context models.
- Implication: do not bury the key instruction or fact in the middle of a long prompt.

R2. Levy, Jacoby and Goldberg, "Same Task, More Tokens", ACL 2024 (arXiv 2402.14848). Abstract-level.
- Finding: reasoning accuracy drops at input lengths far below the technical maximum, with padding from 250 to 3,000 tokens.
- Implication: length itself costs accuracy; cut what does not help.

R3. Shi et al., "Large Language Models Can Be Easily Distracted by Irrelevant Context", ICML 2023 (arXiv 2302.00093). Abstract-level.
- Finding: adding irrelevant information to math problems lowers accuracy markedly; telling the model to ignore irrelevant information helps partly.
- Implication: irrelevant context is not neutral.

R4. Hong, Troynikov and Huber, "Context Rot", Chroma technical report, 2025. https://research.trychroma.com/context-rot. Introduction only.
- Finding: across 18 models, performance becomes less reliable as input grows, even on simple tasks; distractors similar to the target hurt more.
- Caveat: the percentages quoted in secondary write-ups were not verified and are not used.

R5. Jaroslawicz et al., "How Many Instructions Can LLMs Follow at Once?" (IFScale), NeurIPS 2025 (arXiv 2507.11538). Abstract-level.
- Finding: with 10 to 500 simultaneous instructions, the best frontier models reach about 68% at 500; models are biased toward earlier instructions; decay is threshold, linear or exponential by model.
- Implication: fewer instructions, most important first.
- Caveat: the instructions were keyword-inclusion constraints, simpler than real rules.

R6. Sclar et al., "Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design", ICLR 2024 (arXiv 2310.11324). Abstract-level.
- Finding: meaning-preserving format changes moved few-shot accuracy by up to 76 points on LLaMA-2-13B; sensitivity persisted with size and instruction tuning; the best format did not transfer between models.
- Implication: format is not cosmetic; a format tuned on one model may not suit another.
- Caveat: open models, few-shot classification.

R7. He et al., "Does Prompt Formatting Have Any Impact on LLM Performance?", 2024 (arXiv 2411.10541). Abstract-level.
- Finding: GPT-3.5 varied by up to 40% on code translation across plain text, Markdown, JSON and YAML templates; GPT-4 was more robust; no format won everywhere.
- Implication: on strong models, clear structure matters more than which syntax; stay consistent.
- Caveat: OpenAI models only.

R8. Lu et al., "Fantastically Ordered Prompts and Where to Find Them", ACL 2022 (arXiv 2104.08786). Abstract-level.
- Finding: the order of few-shot examples alone can swing results between near state of the art and chance; good orders do not transfer between models.
- Implication: vary examples and do not depend on one arrangement.
- Caveat: GPT-3-era models, classification.

R9. Min et al., "Rethinking the Role of Demonstrations", EMNLP 2022 (arXiv 2202.12837). Abstract-level.
- Finding: replacing demonstration labels with random ones barely hurt; what examples convey is the label space, the input distribution and the format.
- Implication: examples teach shape; make them representative of real inputs.

R10. Zheng et al., "When 'A Helpful Assistant' Is Not Really Helpful: Personas in System Prompts Do Not Improve Performances of Large Language Models", Findings of EMNLP 2024 (arXiv 2311.10054). Abstract-level.
- Finding: across 4 model families and 2,410 factual questions, adding a persona did not improve accuracy compared with no persona; picking the best persona per question automatically worked no better than random.
- Note: version 1 of the preprint claimed the opposite; the published version reverses it.
- Implication: a role line frames tone; it does not add correctness.

R11. Laban et al., "LLMs Get Lost In Multi-Turn Conversation", 2025 (arXiv 2505.06120). Abstract-level.
- Finding: when a task is revealed piece by piece over turns, all tested models did worse than with one complete instruction, a 39% average drop over six generation tasks, mostly from unreliability; models commit early to assumptions and do not recover.
- Implication: give the full specification at once; restart rather than patch a derailed session.

R12. Liu, Geng et al., "Mind Your Step (by Step): Chain-of-Thought Can Reduce Performance on Tasks Where Thinking Makes Humans Worse", ICML 2025 (arXiv 2410.21333). Abstract-level.
- Finding: chain-of-thought lowered performance on three of six tasks, by up to 36.3 points absolute (o1-preview against GPT-4o).
- Implication: more deliberation is not free; leave depth to the model and the effort setting.

R13. Jang, Ye and Seo, "Can Large Language Models Truly Understand Prompts? A Case Study with Negated Prompts", 2022 (arXiv 2209.12711). Abstract-level.
- Finding: on negated task instructions, larger models did worse (inverse scaling), from 125M to 175B parameters, including InstructGPT.
- Caveat: older models. Current Claude handles concrete prohibitions (A6), so the skill uses this only to prefer positive framing where an alternative exists.

R14. Yin et al., "Should We Respect LLMs? A Cross-Lingual Study on the Influence of Prompt Politeness on LLM Performance", SICon 2024 (arXiv 2402.14531). Abstract-level.
- Finding: impolite prompts often lowered performance; extra politeness did not reliably help; the best level differed by language.
- Implication: plain, neutral wording.

R15. EmotionPrompt replication, in "A Looming Replication Crisis in Evaluating Behavior in Language Models? Evidence and Solutions", 2024 (arXiv 2409.20303). Abstract-level.
- Finding: the original's 115% improvement came from picking the best emotional cue; averaged over cues, the gains were 2.58% to 4.42% relative.
- Implication: emotional appeals are not a lever worth their tokens.

R16. Schulhoff et al., "The Prompt Report: A Systematic Survey of Prompt Engineering Techniques", 2024 (arXiv 2406.06608). Abstract-level.
- Content: a vocabulary of 33 terms and a taxonomy of 58 text prompting techniques from a systematic review. Useful for naming techniques; not used as a source of Claude-specific rules.

R17. "Detecting and Rewriting Underspecified Questions Improve QA Performance", Findings of ACL 2026 (arXiv 2602.11938). Abstract-level.
- Finding: 16% to over 50% of benchmark questions are underspecified, models do worse on them, and rewriting them into fully specified versions (answers held fixed) consistently improves accuracy.
- Implication: completing an underspecified request before handing it to a model is a quality lever, not padding.

R18. "Knowing but Not Showing: LLMs Recognize Ambiguity but Rarely Ask Clarifying Questions", 2026 (arXiv 2605.25284). Abstract-level.
- Finding: models that recognize a query as ambiguous when asked still proceed on a silent guess; retrieved context makes them even less likely to ask.
- Implication: the prompt writer must surface and settle open decisions; the reader will not.

R19. Vijayvargiya et al., "Ambig-SWE: Interactive Agents to Overcome Underspecificity in Software Engineering", 2025 (arXiv 2502.13069). Abstract-level.
- Finding: agents struggle to tell well-specified from underspecified tasks; good clarifying information is the main source of gains on underspecified SWE-Bench variants.
- Implication: settle the decisions in the prompt, or ask the user before drafting when guessing would be wrong half the time.

R20. Liu et al., "Is Translation All You Need?" (arXiv 2403.10258), and Enomoto et al., "A Fair Comparison without Translationese", NAACL 2025 (short). Abstract-level.
- Finding: English instructions remain a strong baseline for multilingual tasks on English-centric models; native-language prompts can win on culture-heavy tasks with advanced models; earlier comparisons were biased by machine-translated data.
- Implication: with Claude at ~99% parity (A9), English is chosen for consistency, token cost and fit with code identifiers, not for a large quality gain. Quoted data keeps its own language.

## Where sources disagree, and how the skill resolves it

- Position. Long-context research (R1) and Anthropic (A1) favor putting the question at the end; IFScale (R5) finds a bias toward earlier instructions. Resolution: long material first, then instructions in priority order, with the ask last. The two findings concern different things: where the data sits relative to the question, and the order within a list of rules.
- Negation. Older models failed on negated prompts (R13); Opus 5.5 responds well to a concrete list of things to avoid (A6). Resolution: say what to do where possible; when forbidding, be concrete.
- Personas. Anthropic says a role focuses behavior and tone (A1); Zheng et al. find no accuracy gain (R10). Resolution: one role line for framing, never as the quality lever.
- Reasoning. Classic chain-of-thought work showed gains on older models without built-in thinking; current Claude thinks adaptively, and its docs advise removing "think carefully" lines and not asking for reasoning in the response (A6), while R12 shows deliberation can hurt. Resolution: no reasoning requests in the response; use effort; ask for reflection only at a specific point.
- Emphasis. The skill-authoring guide (A4) shows "MUST filter" as a possible fix for a skipped rule; A1 and A2 warn that emphasis over-triggers and dilutes. Resolution: emphasize one rule that is observed to be skipped, nothing else.

- Brevity versus completeness. Length and irrelevant context cost accuracy (R2, R3, R4), yet underspecified requests also cost accuracy and models rarely ask (R17, R18, R19). Resolution: cut filler (generic, repeated or fetchable text), keep and add substance specific to the task (decisions, edge cases, pitfalls, checks).

## Left out on purpose

- Prompt repetition (Leviathan, Kalman and Matias, 2025, arXiv 2512.14982) improved non-reasoning models; current Claude models think, so it is out of scope.
- Prefill and `budget_tokens` for controlling output or thinking: no longer supported on current Claude models (A1, A6).
- Unverified percentages from secondary write-ups on context rot and personas.
