---
name: mistakes-watchdog
description: Turn mistakes into searchable preventative rules and recall them before repeated work.
---
# Mistakes Watchdog

## When to use
Use after a failure, correction, regression, or repeated workflow hazard.

## Steps
1. Record a concise summary, the cause, and the concrete fix.
2. Derive a reusable rule in the form “When cause, do fix.”
3. Add relevant tags and store the mistake and rule.
4. Search memory for related rules before repeating the task.

## Guardrails
- Keep causes and fixes actionable rather than blame-oriented.
- Do not treat a keyword match as proof that a rule applies; inspect its context.
- Preserve the stored mistake and its derived rule together.

## Output
Return the recorded rule and any relevant recalled rules.
