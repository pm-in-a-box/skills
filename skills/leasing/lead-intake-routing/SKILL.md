---
name: lead-intake-routing
description: Triage inbound leasing leads from email, listing portals, and imported lead lists. Classify by readiness, route to the right next step (tour, application, nurture), and draft follow-up. Use whenever the user says "new leads", "who came in today", or is processing the leasing inbox.
metadata:
  pminabox:
    risk_level: write_with_approval
    department_id: leasing
    tags: [leasing, leads, intake, follow-up]
---

# Lead intake and routing

## When to use

- User asks to go through new leads, tour requests, or leasing inquiries
- Catching up on a leasing inbox that has accumulated
- After a listing refresh or ad push, to process the new traffic

## Inputs

- **source**: Gmail (leasing inbox), NomNom-clipped listing replies, or an imported lead CSV
- **property filter** (optional): if the user asked about one listing specifically
- **time window**: default 24h; honor "today", "since Friday", etc.

## Steps

1. **Gather leads**
   - If email-driven: `gmail_search` the leasing inbox with `newer_than:1d` or user's window, filter to tour/inquiry senders.
   - If imported: `nomnom_list` then `nomnom_query` for the relevant property or date range.
2. **Classify each lead** by signal:
   - **Ready** — has shown readiness to tour/apply: asked a specific time, asked about application, offered move-in date, referenced viewing the listing
   - **Warm** — asked a qualifying question (parking, pets, sq ft) but no tour ask
   - **Cold** — generic "is it still available" with no further signal
   - **Unqualified** — doesn't match listing (wrong number of bedrooms, outside budget, pets/no-pet mismatch)

   For quick heuristic ranking on a larger batch, `run_skill_script` with
   `script: scripts/score_leads.py` — pipe a JSON array of `{id, body}`
   objects on stdin and it will return each lead annotated with a numeric
   `score` and a `bucket` (ready | warm | cold | unqualified), sorted by
   score descending. Use as a first pass; a human still reads the top of
   the list before sending.
3. **Determine the right next action** per category:
   - Ready → draft a tour-scheduling reply (use `tour_scheduling_assistant` skill via activate_skill, or do it inline — include 2–3 proposed times)
   - Warm → draft a qualifying reply that answers their question AND invites a tour
   - Cold → draft a short reply with listing highlights + tour invitation
   - Unqualified → polite "not a fit, here's what might be" reply, OR no reply if it's clearly a bot
4. **Capture to notes** (via `core-notes-memory`) any patterns worth learning from: "5 leads today asked about in-unit laundry — consider updating listing".
5. **Send via approval queue** — all outbound replies go through `core-approval-queue`. Do not hit `gmail_send` directly.

## Example output

> **12 leasing leads since Friday (Harrison 2BR listing)**
>
> **Ready (3)** — drafted tour-invite replies with Tuesday 4p / Thursday 11a / Saturday 10a:
> - Priya Shah (priya@…)
> - Derek Liu (liu.derek+zillow@…)
> - Marisol Chen (marisol@…)
>
> **Warm (4)** — drafted qualifying replies (parking confirmed for 2, sq ft / pets for 1, move-in date for 1)
> **Cold (3)** — drafted short listing-highlight replies
> **Unqualified (2)** — both budget mismatches; drafted polite declines
>
> Also: 2 of the warm leads asked about parking — consider adding parking details to the listing. I'll add a note in `playbooks/harrison-2br.md`.
>
> Send all 10 drafts? (yes / review one by one / cancel)

## Edge cases

- **Duplicate leads across channels** (Zillow + Apartments.com from same person) — dedupe by email/phone before drafting. Reply once.
- **Bot / scraped replies**: subject like "your listing at your property" with no property name — don't draft a reply; mark as FYI.
- **Fair housing concerns**: do not draft replies that touch protected-class topics (race, family status, disability, etc.) — flag to the user to handle manually.
- **Property not in our portfolio**: if a lead asks about a listing pminabox doesn't manage, forward-decline rather than auto-reply.
- **No listing context available**: if `workspace_profile` doesn't have the listing details the lead is asking about, say so in your draft ("let me pull up the listing details and get back to you") — don't invent amenities.

## Do not

- Do not send outbound email without `core-approval-queue`.
- Do not schedule tours directly on the calendar — propose times, wait for the applicant to pick one, THEN create the event.
- Do not collect sensitive information (SSN, DOB, bank details) via email — direct applicants to the application portal.
