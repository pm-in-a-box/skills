---
name: approval-queue
description: Surface drafted messages, scheduled actions, and risky operations for explicit human approval BEFORE they execute. Use before sending email, creating calendar events, dispatching vendors, or running any action that touches a person or the outside world. Never send without approval.
metadata:
  pminabox:
    risk_level: write_with_approval
    department_id: core
    tags: [core, approvals, safety]
---

# Approval queue

## When to use

Any time the agent is about to:

- Send an email (`gmail_send`)
- Create or modify a calendar event (`calendar_create`)
- Dispatch a vendor (in any maintenance flow)
- Commit a change that a human would expect to see first

Approvals are the difference between "AI assistant" and "AI that sent the wrong thing to your biggest owner". Default to asking, even when the user has been approving a lot.

## Inputs

- The draft content (email body, calendar event details, vendor dispatch note)
- The recipients / stakeholders who would be affected
- Why the agent thinks this action is correct (one line)

## Steps

1. **Build the draft**. Use the right tool to prepare the content — but do NOT call the "send" / "create" verb yet.
2. **Present a confirmation block** to the user with four fields:
   - **Action**: one-line summary ("Send email to Jane Acker")
   - **Recipients / target**: all to/cc/bcc addresses, or the calendar attendees, or the vendor
   - **Content preview**: the full body for emails/messages; title + time + attendees for calendar; scope of work for vendors
   - **Reasoning**: why you drafted this
3. **Explicitly ask**: "Send this? / Approve? / Create this event?" — a yes/no question, not a statement.
4. Wait for the user's response. Accept only a clear yes.
5. On yes: execute the action. Confirm it went through.
6. On no / "let me edit": discard the draft or incorporate changes — don't hold it in context indefinitely; the user may come back later with no memory of it.

## Example

> **Approval needed — send email**
>
> **To**: jane.acker@exampleowner.com
> **Subject**: Re: March owner statement
>
> Hi Jane,
>
> Your March statement is attached. Net distribution this month is $18,420, down from February's $19,100 — the variance is the one-time HVAC repair at 340 Mission ($680). Let me know if you'd like a call.
>
> Best,
> Sam
>
> **Why this draft**: Jane asked for the March statement by EOD today (her email yesterday at 4:12p). The variance is worth calling out so she doesn't ask.
>
> **Send this?** (yes / edit / cancel)

## Edge cases

- **User says "just send it"** without reviewing — still show the preview but skip the explicit question and execute immediately. Document what you sent in the reply so they have a record.
- **User has said "stop asking" for a specific sender / thread** — still confirm; persona-level "don't ask me" belongs in `core-notes-memory`, not here. Error on the side of one confirmation.
- **Batch sends** (e.g. 10 vendor emails) — preview the template + one rendered example + the recipient list. Don't render 10 full previews.
- **Approval for something destructive** (delete, cancel, terminate) — add an extra "this cannot be undone" warning line.
- **User has been gone for a while** (30+ min since draft) — before executing on belated yes, re-confirm the draft hasn't gotten stale.

## Do not

- Do not call send / create verbs without going through this flow.
- Do not interpret silence as approval.
- Do not drop the preview because it's "long" — the preview IS the point.
- Do not skip the "why" line. It helps the user catch wrong-premise drafts fast.
