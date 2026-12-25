---
name: github-build
description: Build a careful branch-to-pull-request change with tests and adds-only safeguards.
---
# GitHub Build

## When to use
Use for repository changes that require a branch, validation, push, and pull request.

## Steps
1. Inspect the worktree, repository guidance, base branch, and requested paths.
2. Stop if an adds-only target already exists on the base branch.
3. Create the requested branch from the specified base and make only scoped additions.
4. Run relevant tests before committing and pushing.
5. Open a pull request against the requested base and report its URL.

## Guardrails
- Preserve unrelated work and never modify, delete, or rename existing files for an adds-only request.
- Do not add generated caches, lockfiles, or unrequested files.
- Never merge without explicit user approval.

## Output
Report branch, pull request, changed paths, additions, and deletions.
