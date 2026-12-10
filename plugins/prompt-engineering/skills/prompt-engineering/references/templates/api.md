## API system prompt

Use the standard skeleton (SKILL.md, Standard 2): optional role line, then `<context>`, `<objective>`, `<requirements>`, `<constraints>`, `<pitfalls>`, `<verification>` where a check applies, and `<output>` last. Examples go in `<examples>` with one `<example>` each, inside `<requirements>` or just before `<output>`. No `<ideas>` and no `<budget>`: an API reader acts on every line. With long documents, put them first inside `<materials>` as a `<documents>` block (each `<document>` with `<source>` and `<document_content>`). For long-document tasks, ask Claude to quote the relevant passages into `<quotes>` before answering.

Controls that belong outside the prompt on current models:
- Thinking depth: the `effort` parameter, not "think carefully" lines.
- Strict output shape: Structured Outputs or a tool with an enum, not prefill (prefill on the last assistant turn returns an error from Claude 4.6 onward).

