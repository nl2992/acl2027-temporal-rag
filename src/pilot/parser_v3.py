"""Repaired cue-and-regex query parser (E4 cheap baseline). Rules were written while reading the development questions
(annotation/codex_sim2/q_dev.csv, dev/dev2 families) only. router.py and dateparse.py are unchanged.
parse_v3(question) -> (intent, t, h)."""
import re
from dateparse import find_dates, TODAY

P = r"(?:publish\w*|publications?|released?|available|issued|appeared|material|information|sources?|evidence|in print|on record|public(?:ly)?|known)"
# "later publications may be used": no horizon
LATER_OK = re.compile(rf"{P}[^.?]{{0,30}}\b(afterwards?|since|later|after that)\b|\b(later|subsequent) {P}|\bhindsight\b", re.I)
NO_LATER = re.compile(r"\b(no|not|nothing|without|ignor\w+|exclud\w+|disregard\w*)\b[^.?]{0,40}\b(later|after|subsequent|hindsight)", re.I)
LATEST = re.compile(r"\b(newest|latest|most recent(?:ly)?|last)\b", re.I)
PUBWORD = re.compile(r"\b(publish\w*|issued|appeared|in print|announced|released|printed|on record)\b", re.I)
PENDING = re.compile(r"whether or not|even (if|though)|await\w*|not yet|yet to take effect|still pending|regardless of", re.I)
INFORCE = re.compile(r"\b(applied|applies|apply|governed|governs?|governing|in (force|effect|operation)|effective|operative|legally|binding|controlled|controlling|stood)\b", re.I)
# a knowledge restriction: a publication word and a bounding preposition just before (or just after) a date
BEFORE = re.compile(rf"({P}[^.?;]{{0,45}}?\b(by|before|through|until|as of|on|later than|up to|to)|\b(as of|by|through)\b[^.?;]{{0,5}})\W*$", re.I)
H_BEFORE = re.compile(rf"({P}[^.?;]{{0,45}}?\b(by|before|through|until|as of|later than|up to|on or before)|\b(cut-?off( of| date)?))\W*$", re.I)
H_AFTER = re.compile(r"^\W*(as (the|a|your|my) (publication |knowledge )?cut-?off|as the (publication )?deadline)", re.I)
RESTRICTED = re.compile(rf"\b(from|based (solely |only )?on|using|with|relying on|restrict\w*|limit\w*|only|solely|according to)\b[^?]{{0,60}}{P}|{P}[^.?;]{{0,40}}\b(by|before|through|until|as of|later than|up to)\b|cut-?off", re.I)

def parse_v3(q):
    ds = find_dates(q)
    if not ds or all(d == TODAY for _, d, _ in ds): return "current", TODAY, TODAY
    # which date, if any, is introduced as the publication horizon
    h = None
    for pos, d, _ in ds:
        before = q[max(0, pos - 70):pos]
        rest = re.sub(r"^\W*(\d{1,2}(st|nd|rd|th)?\s+)?([A-Za-z]+\.?\s+)?(\d{1,2}(st|nd|rd|th)?,?\s+)?\d{4}|^\d{4}-\d\d-\d\d", "", q[pos:])
        if H_BEFORE.search(before) or H_AFTER.search(rest): h = d; break
    latest = LATEST.search(q) and PUBWORD.search(q)
    permissive = LATER_OK.search(q) and not NO_LATER.search(q)
    if latest and (PENDING.search(q) or not INFORCE.search(q)):
        d = h or ds[0][1]
        return "known_at", d, d
    if permissive:
        return "valid_at", ds[0][1], TODAY
    others = [d for _, d, _ in ds if d != h]
    if INFORCE.search(q):
        if h is not None and RESTRICTED.search(q): return "valid_known", (others[0] if others else h), h
        if len({d for _, d, _ in ds}) > 1:   # two dates: the one after a bounding preposition is the horizon
            hs = [d for pos, d, _ in ds if BEFORE.search(q[max(0, pos - 70):pos])]
            hh = hs[0] if hs else ds[-1][1]
            return "valid_known", next(d for _, d, _ in ds if d != hh), hh
        if RESTRICTED.search(q): return "valid_known", ds[0][1], ds[0][1]
        return "valid_at", ds[0][1], TODAY
    if PUBWORD.search(q):
        d = h or ds[0][1]
        return "known_at", d, d
    return "valid_at", ds[0][1], TODAY
