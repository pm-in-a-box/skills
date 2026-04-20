"""Score a list of leasing leads by readiness-to-apply.

Input: one JSON array on stdin. Each element should be an object with at
least {"id": ..., "body": "..."}. Any other fields pass through.

Output: pretty-printed JSON with each lead annotated with a numeric
"score" and a "bucket" (ready|warm|cold|unqualified), sorted by score
descending.

Heuristic — tuned for leasing inbox triage:
  +10  mentions a tour time or "tour"
  + 7  mentions application / apply
  + 4  mentions move-in date / specific dates
  + 2  asks a qualifying question (parking, pets, sq ft)
  - 6  looks like investor/commercial spam (buyer, investor, portfolio)

Categories:
  score >= 10  -> ready
  score >=  4  -> warm
  score >=  0  -> cold
  score <   0  -> unqualified
"""
import json
import re
import sys


TOUR_RE = re.compile(r"\btour\b|\b(?:visit|see|view)\b.+\b(?:apartment|unit|place|property)\b", re.I)
APPLY_RE = re.compile(r"\bappl(?:y|ication|ied)\b", re.I)
MOVEIN_RE = re.compile(r"\bmove[- ]?in\b|\b(?:19|20)\d\d[-/]\d\d?[-/]\d\d?\b|\b\d+(?:st|nd|rd|th)\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*\b", re.I)
QUALIFY_RE = re.compile(r"\b(?:parking|pet(?:s|-friendly)?|sq ?ft|square feet|laundry|utilities|deposit)\b", re.I)
INVESTOR_RE = re.compile(r"\b(?:investor|investment|buyer|purchase|portfolio|commercial)\b", re.I)


def score(body: str) -> int:
    s = 0
    if TOUR_RE.search(body):
        s += 10
    if APPLY_RE.search(body):
        s += 7
    if MOVEIN_RE.search(body):
        s += 4
    if QUALIFY_RE.search(body):
        s += 2
    if INVESTOR_RE.search(body):
        s -= 6
    return s


def bucket(score: int) -> str:
    if score >= 10:
        return "ready"
    if score >= 4:
        return "warm"
    if score >= 0:
        return "cold"
    return "unqualified"


def main() -> None:
    raw = sys.stdin.read()
    if not raw.strip():
        print("no input on stdin", file=sys.stderr)
        sys.exit(2)
    try:
        leads = json.loads(raw)
    except json.JSONDecodeError as err:
        print(f"invalid JSON: {err}", file=sys.stderr)
        sys.exit(2)
    if not isinstance(leads, list):
        print("input must be a JSON array of lead objects", file=sys.stderr)
        sys.exit(2)

    out = []
    for lead in leads:
        if not isinstance(lead, dict):
            continue
        body = str(lead.get("body", ""))
        s = score(body)
        annotated = dict(lead)
        annotated["score"] = s
        annotated["bucket"] = bucket(s)
        out.append(annotated)

    out.sort(key=lambda x: x["score"], reverse=True)
    json.dump(out, sys.stdout, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
