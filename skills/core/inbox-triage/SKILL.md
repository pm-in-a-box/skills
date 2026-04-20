---
name: inbox-triage
description: Prioritize incoming email and surface what needs attention first. Use when the user asks to check, review, or summarize their inbox; or when starting the day and wanting to know what matters. Covers Gmail across one or more connected accounts.
metadata:
  pminabox:
    risk_level: read_only
    department_id: core
    tags: [core, operations, email, triage]
---

# Inbox triage

## When to use

- User asks "what's in my inbox", "anything urgent", "what do I need to look at"
- Start of a working session when context-setting matters
- After a known event (PTO, a long meeting) when catching up

## Inputs

- **account** (optional): a specific Google account email if the user has several connected. If omitted, triage the primary account.
- **time window** (optional): default is the last 24 hours; honor explicit requests like "today", "since Friday", "this week".

## Steps

1. Call `gmail_search` with a query that bounds the time window: `newer_than:1d` for a day, `newer_than:7d` for a week. Add `is:unread` if the user said "unread".
2. For each thread, look at sender, subject, and snippet to categorize:
   - **Urgent** — explicit deadlines, legal/compliance, owner requests, resident emergencies, escalations
   - **Waiting on me** — questions, requests for action, review asks
   - **FYI** — newsletters, receipts, automated system mail
3. For the top 3–5 Urgent / Waiting items, call `gmail_read` to get the full body so the summary is accurate.
4. Return a short summary organized by category. Mention message counts, not the full list — the user can ask for more detail.

## Example output

> You have **3 urgent**, **5 waiting on you**, and **12 FYI** messages since yesterday.
>
> **Urgent**
> - Jane Acker (owner, 340 Mission St.): wants the March statement by EOD
> - City of Oakland: RBAP renewal deadline is April 28
> - Resident at 12 Laguna #204: no hot water since this morning
>
> **Waiting on you**
> - 2 application follow-ups from yesterday's tours
> - Vendor invoice approval ($1,240 to Ace Plumbing)
> - Three tour requests for the Harrison listing
>
> FYI: 4 receipt emails, a Zillow weekly report, 7 listing inquiries already routed to the leasing inbox.
>
> Want me to open any of these?

## Edge cases

- **Empty inbox in the window**: say so plainly. Don't invent work.
- **One sender dominates**: flag it ("12 of 20 messages are from Smart Alarm Systems — likely a daily log; want me to filter these?")
- **Multiple accounts**: if the user has several Google accounts connected, ask which one — don't silently triage only the default.
- **Automated notifications**: treat them as FYI even if the subject contains "urgent" keywords. A sender rule is more reliable than subject keywords.
- **Old threads bumped by a new reply**: the new reply dictates the category, not the original thread's age.

## Do not

- Do not mark messages as read, archive, or reply in this skill. That requires a separate action and should go through `core-approval-queue`.
- Do not include message bodies verbatim unless the user asks — the summary is the product.
