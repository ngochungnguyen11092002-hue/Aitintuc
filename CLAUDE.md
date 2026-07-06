# CLAUDE.md

Guidance for AI assistants (Claude Code and others) working in this repository.

## Current state

This repository is a **fresh, essentially empty project**. As of this writing it
contains only:

- `README.md` — a single-line title (`# Aitintuc`)
- `CLAUDE.md` — this file

There is **no source code, no build system, no dependency manifest, no tests,
and no CI configuration yet.** Do not assume a language, framework, or directory
layout exists — none has been established. The name "Aitintuc" suggests a Vietnamese
project ("AI tin tức" ≈ "AI news"), but nothing in the repo confirms a purpose,
stack, or scope. Confirm intent with the user before scaffolding.

## Working conventions

### Git branches

- The default branch is `main`.
- Feature/assistant work happens on dedicated branches (e.g. `claude/<topic>`).
- **Never push directly to `main`** without explicit permission. Develop on a
  feature branch, commit with clear messages, and push there.

### Commits

- Write clear, descriptive commit messages that explain the *why*, not just the *what*.
- Keep this `CLAUDE.md` up to date as the codebase grows (see below).

## For the assistant: bootstrapping this repo

Because there are no conventions to follow yet, when asked to add code:

1. **Ask first** if the language, framework, and project purpose are unclear.
   Don't silently pick a stack.
2. Once a stack is chosen, establish the standard scaffolding for it (dependency
   manifest, `.gitignore`, formatter/linter config, test runner, a minimal CI
   workflow) so future work has a foundation.
3. **Immediately update this file** to document the real structure, commands,
   and conventions as they come into existence. Replace the placeholder sections
   below.

## Structure (to be filled in)

_No project structure exists yet. Document directories and their responsibilities
here once code is added._

## Development workflow (to be filled in)

_No build, test, lint, or run commands exist yet. Once tooling is added, record
the exact commands here, e.g.:_

- Install dependencies: _TBD_
- Run the app: _TBD_
- Run tests: _TBD_
- Lint / format: _TBD_

## Key conventions (to be filled in)

_No code-level conventions have been established. Document naming, formatting,
error-handling, and architectural patterns here as they emerge._
