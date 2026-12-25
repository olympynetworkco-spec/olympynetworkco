---
name: chart-screenshot
description: Capture and visually inspect chart or dashboard screenshots with a strict size gate.
---
# Chart Screenshot

## When to use
Use for chart, dashboard, and visual-regression QA where a rendered image is useful.

## Steps
1. Select Playwright or Obscura and capture the requested page.
2. Save the screenshot at the requested output path.
3. Confirm the file is larger than 10 KB.
4. Inspect the captured image visually for layout, labels, and clipped content.

## Guardrails
- Plan capture before executing browser tooling; do not make unrequested network calls.
- Reject missing or 10 KB-and-smaller files.
- A passing size check does not replace visual inspection.

## Output
Provide the capture path, byte-size QA result, dimensions when available, and visual findings.
