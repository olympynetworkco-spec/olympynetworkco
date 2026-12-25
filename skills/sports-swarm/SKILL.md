---
name: sports-swarm
description: Coordinate sports analysis across Olympy agents and require Claude approval.
---
# Sports Swarm

## When to use
Use for multi-agent sports analysis that combines information gathering and quantitative estimates.

## Steps
1. Robin gathers sports intelligence and source context.
2. Muse coordinates the task and assigns focused work.
3. Alfred handles local-server and repository-facing integration.
4. DeepSeek runs seeded Monte Carlo simulations; Gemini handles algebra, EV, and Kelly.
5. Claude evaluates the results and casts the required PASS on the decision board.

## Guardrails
- Treat forecasts as estimates, not guarantees.
- Keep simulations deterministic with an explicit seed when reproducibility matters.
- No swarm decision is approved without Claude PASS; Claude FAIL blocks approval.
- Require a majority of non-abstaining votes to PASS.

## Output
Summarize agent contributions, assumptions, verification findings, and the decision-board result.
