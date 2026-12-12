# Context Rediscovery Contract

Read these in order at the start of every session:

1. `docs/ai/context/index.md` (this file)
2. `docs/ai/context/current_state.md` — what is in flight right now
3. `docs/ai/context/open_loops.md` — unfinished work, decisions, blockers
4. `docs/ai/context/integrations.md` — external systems and operational caveats
5. Durable knowledge in `docs/ai/`: `system_patterns.md`, `tech_context.md`, `testing.md`,
   `formatting.md`, `conventions.md`

## Split

- `docs/ai/context/` — volatile. Session state, handoffs, operational facts. Expected to churn.
- `docs/ai/` (rest) — durable. Architecture, conventions, constraints. Changes with decisions.

## Repository shape

This repo is a collection of loosely-coupled tools around one workflow: getting drone footage off
an SD card, organising it, processing it, and putting it in front of people.

| Path | What it is | Stack |
|---|---|---|
| `scripts/` | Import, organise and clip-generation shell scripts | Bash |
| `drone-parser-django/` | Catalogue of shoots, photos and galleries | Django + SQLite |
| `photo-processor/` | Batch stills processing with named presets | Python |
| `drone-website/` | Public marketing and lead-capture site | Static HTML/CSS/JS |
| `docs/ai/` | Project memory (this directory) | Markdown |

Top-level `*.md` files are business planning documents, not technical specs.

## Note on `docs/ai/` accuracy

`system_patterns.md`, `tech_context.md`, `testing.md`, `formatting.md` and `conventions.md` are
still the **unedited Promptosaurus templates** — placeholder headings, no project content. Treat
them as empty, not as authority. The `context/` files here are real.
