---
name: notes-memory
description: Persist durable workspace notes, playbooks, and procedures to ~/.pminabox/{notes,playbooks}/ so future sessions can build on them. Use when the user says "remember this", "save this as…", "make a playbook", or teaches a repeatable procedure. Keeps SOUL.md strictly for persona — never write transcripts or task state there.
metadata:
  pminabox:
    risk_level: write_with_approval
    department_id: core
    tags: [core, memory, playbooks, notes]
---

# Notes and memory

## When to use

- User says "remember", "save this", "make a note", "add to my playbook"
- After resolving a non-trivial workflow — capture the steps so the next run is cheaper
- When the user corrects a procedure ("next time, always check X first")

## Where things go

| Kind of content | Path | Example |
|---|---|---|
| User/project facts | `~/.pminabox/notes/<topic>.md` | `notes/owners.md`, `notes/340-mission.md` |
| Step-by-step procedures | `~/.pminabox/playbooks/<workflow>.md` | `playbooks/monthly-owner-statements.md` |
| Persona/identity directives | `~/.pminabox/SOUL.md` (append via a separate soul-update flow — NOT this skill) | tone, name, permanent preferences |

**Never write transcripts, inbox summaries, task execution logs, or temporary project state into SOUL.md.** That file is reserved for persona. If you catch yourself wanting to write "here's what we did today" into SOUL, it belongs in a dated notes file instead.

## Inputs

- **topic or workflow name** — becomes the filename (kebab-case, no path separators)
- **content** — the note or playbook body; the user's exact words are usually what they want preserved, not your paraphrase
- **merge or replace** — if the file exists, default to merging (add a dated section) unless the user explicitly says "replace"

## Steps

1. Decide the target path: `notes/` for facts/references, `playbooks/` for procedures. If unclear, ask.
2. Call `markdown_read` on the target path to check for existing content.
3. If it exists:
   - **Merge**: append a new dated section with a heading (`## 2026-04-28 — <subheading>`). Preserve the prior content.
   - **Replace**: confirm with the user first. Overwriting is destructive.
4. Call `markdown_write` with the final content.
5. **Always tell the user the exact file path you wrote to.** They need to be able to trace where their notes are stored.

## Example

**User**: "Remember that Marcus Chen prefers DocuSign, not PDF attachments, for leases."

**Right**:
1. `markdown_read notes/residents.md` → returns "(file not found)"
2. Compose content:
   ```
   # Residents — preferences

   ## Marcus Chen
   - Lease signing: prefers DocuSign, not PDF attachments. (captured 2026-04-28)
   ```
3. `markdown_write notes/residents.md`
4. Reply: "Saved to ~/.pminabox/notes/residents.md."

---

**User**: "Make a playbook for handling noise complaints."

1. `markdown_read playbooks/noise-complaints.md` → doesn't exist
2. Draft a structured playbook (Trigger, Steps, Escalation, Documentation) — keep it to what the user told you; don't invent steps.
3. Write it.
4. Reply with the path so the user can open and edit it later.

## Edge cases

- **Conflicting entries** (e.g. old note says "X prefers email", new says "X prefers phone") — don't silently overwrite. Leave both with dates and flag the conflict in your reply.
- **User says "remember" but it's persona-level** ("remember I prefer formal tone") — that's SOUL.md, not notes. Recognize the distinction, don't just dump it here.
- **Very long content** — if the user pastes 10K+ chars, confirm they want the whole thing stored (this pressures the context budget on future runs).
- **Search before write** — before creating a new file, check whether an existing notes file already covers the topic. Consolidation beats proliferation.

## Do not

- Do not write outside `~/.pminabox/`.
- Do not write persona/identity directives here — those go to SOUL.md via the appropriate flow.
- Do not write anything without telling the user the exact file path.
- Do not overwrite existing files without confirmation.
