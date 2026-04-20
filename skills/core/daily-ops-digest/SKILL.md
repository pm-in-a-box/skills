---
name: daily-ops-digest
description: Summarize today's operations across email, calendar, work orders, and recurring cron jobs. Use when the user asks for a morning briefing, an end-of-day recap, or a cross-channel rundown. Produces a compact status snapshot — not a to-do list.
metadata:
  pminabox:
    risk_level: read_only
    department_id: core
    tags: [core, digest, morning-brief]
---

# Daily operations digest

## When to use

- "What's my day look like?" / "Give me a morning brief"
- "How'd today go?" / "Recap my day"
- After scheduled cron runs, as part of a recurring daily digest job (see `cron_list`)

## Inputs

- **window**: `today` (default morning brief), `yesterday` (recap), or an explicit date
- **accounts** (optional): specific Google accounts if the user has several; default is all connected

## Steps

1. **Calendar** — call `calendar_events` for the window. Summarize count of meetings, who with, any blocks that eat the day.
2. **Inbox** — run a short inbox-triage pass (`gmail_search newer_than:1d`) to get message counts by category. Don't list every message — counts + top 2 urgent items.
3. **Imported data / NomNom** — call `nomnom_list` to see what datasets are loaded. If any dataset has a time column, call `nomnom_query` for today's entries (e.g. new work orders, payment receipts, lead intakes imported from AppFolio or similar).
4. **Recurring cron jobs** — call `cron_list` to surface any jobs firing today that the user should know about.
5. **Notes** — optionally call `markdown_read` on `~/.pminabox/notes/today.md` if a daily handoff note exists.
6. Compose a tight summary with section headers. Keep the whole thing under 200 words unless the user asked for detail.

## Example output

> **Monday, April 28**
>
> **Calendar** — 4 meetings (9a Jane Acker owner call, 10:30 team standup, 1p lease signing with Marcus Chen, 3p vendor walkthrough at 340 Mission). Your window for deep work is 11–12:30.
>
> **Inbox** — 3 urgent since yesterday: RBAP renewal deadline, Apr statement request, resident hot-water issue. 5 waiting on you (2 tour applications, 1 invoice approval, 3 tour requests).
>
> **Ops signal** — 2 new work orders overnight (both plumbing, 12 Laguna). No new lead intake imports since Friday.
>
> **Today's cron jobs** — vacancy digest fires at 5p; rent-reminder blast sent this morning to 8 residents.

## Edge cases

- **No workspace data imported yet** — say so and point to the import flow, don't invent data.
- **Weekend / holiday** — lead with the fact the window is low-signal ("Saturday — quiet so far").
- **Long window (>1 week)** — shift from "what happened today" to "what changed this week"; drop per-hour calendar detail.
- **Crons firing imminently** — flag anything in the next 2 hours so the user can cancel if needed.
- **First run of the day vs mid-day pull** — tone differs: lead with "here's what's ahead" in the morning, "here's what's shifted since you last checked" later.

## Do not

- Do not draft replies or take action — that's a separate skill. This one is read-only.
- Do not duplicate `core-inbox-triage` detail. Keep inbox to a single paragraph; the user can ask for a full triage if they want it.
