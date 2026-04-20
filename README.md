# skills (pm-in-a-box)

First-party [agentskills.io](https://agentskills.io)–compatible skills for [PM in a Box](https://github.com/pminabox/pminabox).

Each skill is a directory under `skills/<category>/<name>/` containing a `SKILL.md` file with YAML frontmatter and a markdown body. The pminabox runtime pulls this repository at build time via `go.mod` and embeds every skill into the binary.

## Layout

```
skills/
├── core/                          Always-loaded skills — pinned into the system prompt.
│   ├── inbox-triage/SKILL.md
│   ├── daily-ops-digest/SKILL.md
│   └── ...
├── leasing/                       On-demand skills — surfaced to the agent via activate_skill.
│   └── lead-intake-routing/SKILL.md
└── maintenance/
    └── work-order-intake-triage/SKILL.md
```

Path convention: any skill under `skills/core/` is loaded into every session's system prompt. Everything else is model-activated via the `activate_skill` tool.

## Contributing a skill

1. Fork this repo.
2. Create `skills/<category>/<your-skill-name>/SKILL.md`. The skill name must match the directory name and follow the [agentskills.io spec](https://agentskills.io/specification) (lowercase letters, digits, single hyphens; 1–64 chars).
3. Write a crisp `description` (the agent uses it to decide when to activate your skill — include keywords like "leasing", "owner statement", "work order", etc.).
4. Body sections we recommend: **When to use**, **Inputs**, **Steps**, **Examples**, **Edge cases**.
5. Keep the body under 500 lines. Split long reference material into `references/<file>.md` and link from the body.
6. Reference pminabox's built-in tools by name in Steps (e.g. `gmail_search`, `nomnom_query`, `markdown_write`).
7. Open a PR. CI will validate frontmatter and the `name` field.

```markdown
---
name: your-skill-name
description: One-line summary of what this skill does and when to use it.
metadata:
  pminabox:
    risk_level: read_only          # read_only | write_with_approval | advisory
    department_id: leasing          # or accounting, finance, legal, maintenance, marketing, engineering_systems
    tags: [leasing, follow-up]
---

# Title

## When to use
...
```

## Using this module

The pminabox runtime imports this repo as a Go module:

```go
import pminaboxskills "github.com/pm-in-a-box/skills"

// pminaboxskills.Skills is an embed.FS rooted at the repo's skills/ tree.
```

Local dev (sibling-worktree): add `replace github.com/pm-in-a-box/skills => ../../skills` to the consumer repo's `go.mod` so edits show up on `air` rebuild.

## License

MIT.
