---
name: work-order-intake-triage
description: Classify incoming maintenance requests by urgency, surface emergencies first, and prep vendor dispatch drafts. Use when the user asks about maintenance requests, new work orders, what came in overnight, or any "do we have a plumber today" style question.
metadata:
  pminabox:
    risk_level: write_with_approval
    department_id: maintenance
    tags: [maintenance, work-orders, triage, vendors]
---

# Work-order intake triage

## When to use

- User asks "any work orders", "what came in overnight", "what's broken"
- Start-of-day maintenance sweep
- After an emergency (storm, heat wave) when intake will have spiked

## Inputs

- **source**: Gmail (resident messages + AppFolio/Buildium notifications), imported work-order CSV via NomNom, or both
- **window**: default 24h
- **property filter** (optional)

## Steps

1. **Gather requests**
   - `gmail_search newer_than:1d "maintenance" OR "broken" OR "leak" OR "not working"` for resident-sent signals
   - `nomnom_list` then `nomnom_query` against any imported work-order domain (e.g. AppFolio export)
2. **Classify by urgency** using these rules:
   - **Emergency (respond now)**: no hot water + winter, no heat + winter, gas leak, active water leak, fire/smoke, lock-out (especially for children/elderly), sewage backup, elevator stuck, electrical hazard
   - **Urgent (same-day dispatch)**: one-zone heat/AC out, refrigerator out with food loss risk, major appliance out, only-bathroom issues
   - **Routine (schedule within 3–5 days)**: squeaky door, slow drain, cosmetic issues, non-urgent appliance requests
   - **Not actually a work order**: lease questions, parking complaints, noise complaints (route to the right workflow instead)
3. **Draft a vendor dispatch** per urgent/emergency request via `vendor-dispatch-prep` (or inline). The draft should include: address, unit, tenant contact, symptom description, access notes (e.g. "key under mat", "need to call before entering"), and preferred vendor if a relationship exists (search `notes/vendors.md`).
4. **Reply to the resident** to acknowledge — a human knowing their issue is being worked on reduces follow-up pressure. Use `core-approval-queue` to send.
5. **Track** — if a `work_orders` NomNom domain exists, note the triage classification in the note; otherwise add a dated entry to `playbooks/maintenance-log.md`.

## Example output

> **5 maintenance signals since yesterday**
>
> **Emergency (1)** — 12 Laguna #204 (resident Marcus Chen): no hot water since this morning. Drafted dispatch to Ace Plumbing (preferred for 12 Laguna per vendor notes). Drafted "on it, vendor en route" reply to Marcus.
>
> **Urgent (1)** — 340 Mission #12 (resident Priya Shah): fridge out, food spoilage risk. Drafted dispatch to AMS Appliance. Drafted acknowledgment to Priya with 4-hour ETA.
>
> **Routine (2)** — slow bathroom drain @ 205 Oak, broken blinds @ Harrison #3. Both scheduled in the next 3 days via Turner Property Services.
>
> **Not a work order (1)** — 340 Mission #8 complaining about upstairs noise. Not maintenance; flagging for manual response.
>
> Send the 3 dispatches and 2 tenant acknowledgments? (yes / review / cancel)

## Edge cases

- **Same issue, multiple residents** (hall-way outage, building-wide heat): consolidate into one dispatch, broadcast one acknowledgment to all affected.
- **Repeat requests** (resident has submitted the same issue 3x): pull history from `nomnom_query` on the work-order domain, call it out. Probably a quality-of-service issue with the previous vendor.
- **Vendor relationship unknown**: if no preferred vendor for that property in notes, ask the user before dispatching. Don't default to "first vendor found".
- **After-hours emergency**: include "this is after-hours" in the dispatch so the vendor sees it.
- **Tenant describes symptoms poorly** ("there's a weird sound"): draft a clarifying reply first, don't dispatch to a symptom you can't categorize.
- **Building-wide emergencies** (fire alarm, gas): escalate to the user immediately — this is beyond a dispatch-draft flow.

## Do not

- Do not dispatch vendors without approval. The `core-approval-queue` flow is mandatory for dispatch even when urgent.
- Do not promise ETAs in the tenant acknowledgment unless the vendor has confirmed availability.
- Do not commit to costs or approve vendor invoices in this flow — that's a separate accounting workflow.
