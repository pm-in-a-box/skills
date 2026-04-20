---
name: imported-doc-search
description: Search imported workspace data (CSV, XLSX, JSON, browser-extracted pages) BEFORE falling back to code or guessing. Use when the user references a file they imported, a dataset, a prior lookup, or anything they said "I saw / I found / I uploaded". Always check here first.
metadata:
  pminabox:
    risk_level: read_only
    department_id: core
    tags: [core, search, data, nomnom]
---

# Imported document search

## When to use

This is a **retrieval-first** skill. Use it BEFORE `run_code` whenever:

- The user says "find the one where…", "which ones are…", "look up…"
- The user references something they imported: "the rent roll I uploaded", "the lead list from Friday"
- The user mentions a domain they saved: "that Zillow listing I clipped", "the article I read last night"
- You're asked about counts, totals, or subsets of imported records

## Inputs

- User's description of what they're searching for
- Optionally: the dataset name (if they said which file)

## Steps

1. **List domains first** — always call `nomnom_list` before `nomnom_query` or `nomnom_get`. This tells you what datasets are loaded and how they're named. Don't assume a dataset exists.
2. **Query if looking for a subset** — call `nomnom_query` with a substring or keyword. This returns matching records without pulling the whole dataset. Prefer this for finding needles in large data.
3. **Get if fetching whole records** — call `nomnom_get` with the domain + optional pagination. Use only after narrowing with query, or when the dataset is known to be small.
4. If nothing matches, **say so explicitly** and ask whether the user wants to re-import or check elsewhere. Don't silently fall back to `run_code`.
5. Return only the fields that matter. Full records are usually overkill; the user asked a specific question.

## Examples

**User**: "Find the vendor invoices over $500 from last month."

**Wrong**: Jump straight to `run_code` writing pandas against a path the user didn't mention.

**Right**:
1. `nomnom_list` → confirms "vendor_invoices" domain exists
2. `nomnom_query domain=vendor_invoices query="2026-03"` → returns March rows
3. Filter client-side for amount > 500 (or re-run query if the dataset supports numeric filters)
4. Reply with counts + top items

---

**User**: "What did that Zillow listing at 340 Mission say about parking?"

1. `nomnom_list` → reveals "zillow" domain with clipped listings
2. `nomnom_query domain=zillow query="340 Mission"` → finds the clip
3. `nomnom_get` with the matched ID → pull the full page text
4. Quote the parking section back

## Edge cases

- **Domain not loaded**: the user referenced something that was never imported. Say so and ask where it should come from (re-import? Gmail attachment? Browser clip via NomNom extension?).
- **Ambiguous query**: match count is large (>20). Ask the user to narrow — date range, property, vendor name.
- **Zero matches after a reasonable query**: don't pivot to `run_code` without telling the user. Often the user's assumption is wrong and they need to confirm before more work happens.
- **Multiple similar domains** (e.g. `rent_roll` and `rent_roll_historical`): ask which one, or search both and label results by source.

## Do not

- Do not use `run_code` for simple lookup/filter tasks when `nomnom_query` would work. `run_code` is a fallback for computation, formatting, or novel transforms — not for searching imported data.
- Do not paginate aimlessly through `nomnom_get` looking for a match. That's what `nomnom_query` is for.
