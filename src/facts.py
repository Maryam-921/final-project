import re
from collections import Counter

NUM_WORDS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
             "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
             "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
             "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60}
_WORDS = "|".join(sorted(NUM_WORDS, key=len, reverse=True))
NUM = r"(\d+(?:,\d{3})*(?:\.\d+)?|" + _WORDS + r")"

MONTH_NUM = {m: i + 1 for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july",
     "august", "september", "october", "november", "december"])}
MONTH_NAME = {v: k.capitalize() for k, v in MONTH_NUM.items()}
MONTHS = "|".join(MONTH_NUM)

DUR_MIN = {"second": 1 / 60, "minute": 1, "min": 1, "hour": 60, "hr": 60,
           "day": 1440, "week": 10080, "month": 43200, "year": 525600}

UNIT = {}
for names, canon, factor in [
    (["kg", "kilogram", "kilograms"], "g", 1000), (["g", "gram", "grams"], "g", 1),
    (["mg"], "g", 0.001), (["ml"], "ml", 1),
    (["l", "litre", "litres", "liter", "liters"], "ml", 1000),
    (["oz", "ounce", "ounces"], "oz", 1), (["lb", "lbs"], "lb", 1),
    (["tsp", "teaspoon", "teaspoons"], "tsp", 1),
    (["tbsp", "tablespoon", "tablespoons"], "tbsp", 1), (["cup", "cups"], "cup", 1)]:
    for n in names:
        UNIT[n] = (canon, factor)

MONEY_SYM = re.compile(r"[£$€]\s?(\d+(?:,\d{3})*(?:\.\d+)?)")
MONEY_WORD = re.compile(r"\b" + NUM + r"\s+(?:pounds?|dollars?|euros?)\b")
TEMP = re.compile(r"(\d+)\s?°\s?([cf])\b")
PERCENT = re.compile(r"(\d+(?:\.\d+)?)\s?(?:%|per\s?cent)")
TIME_AMPM = re.compile(r"\b(\d{1,2})(?::(\d{2}))?\s?(am|pm)\b")
TIME_24 = re.compile(r"\b([01]?\d|2[0-3]):([0-5]\d)\b")
DATE_DM = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?(" + MONTHS + r")\b")
DATE_MD = re.compile(r"\b(" + MONTHS + r")\s+(\d{1,2})(?:st|nd|rd|th)?\b")
DURATION = re.compile(r"\b" + NUM + r"[\s-]*(seconds?|minutes?|mins?|hours?|hrs?|days?|weeks?|months?|years?)\b")
QTY = re.compile(r"\b" + NUM + r"\s?(" + "|".join(sorted(UNIT, key=len, reverse=True)) + r")\b")
WEEKDAY = re.compile(r"\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b")

NEG = re.compile(r"\b(?:not|no|never|cannot|without|neither|nor)\b|n't\b")
COND = re.compile(r"\b(if|unless|otherwise|until|before|after|provided)\b")


def to_num(tok):
    tok = tok.replace(",", "")
    return NUM_WORDS[tok] if tok in NUM_WORDS else float(tok)


def _clean(text):
    return text.lower().replace("’", "'")


def extract_facts(text):
    """Return [(position, kind, value)] sorted by position, with values normalised."""
    t = _clean(text)
    facts, taken = [], []

    def add(kind, value, m):
        s, e = m.span()
        if any(s < te and ts < e for ts, te in taken):
            return  # already consumed by a higher-priority pattern
        taken.append((s, e))
        facts.append((s, kind, value))

    for m in MONEY_SYM.finditer(t):  add("money", to_num(m.group(1)), m)
    for m in MONEY_WORD.finditer(t): add("money", to_num(m.group(1)), m)
    for m in TEMP.finditer(t):       add("temp", f"{m.group(1)}°{m.group(2).upper()}", m)
    for m in PERCENT.finditer(t):    add("percent", to_num(m.group(1)), m)
    for m in TIME_AMPM.finditer(t):
        h, mn, ap = int(m.group(1)), int(m.group(2) or 0), m.group(3)
        if ap == "pm" and h < 12: h += 12
        if ap == "am" and h == 12: h = 0
        add("time", f"{h:02d}:{mn:02d}", m)
    for m in TIME_24.finditer(t):
        add("time", f"{int(m.group(1)):02d}:{m.group(2)}", m)
    for m in DATE_DM.finditer(t):    add("date", (MONTH_NUM[m.group(2)], int(m.group(1))), m)
    for m in DATE_MD.finditer(t):    add("date", (MONTH_NUM[m.group(1)], int(m.group(2))), m)
    for m in DURATION.finditer(t):
        add("duration", round(to_num(m.group(1)) * DUR_MIN[m.group(2).rstrip("s")], 3), m)
    for m in QTY.finditer(t):
        canon, factor = UNIT[m.group(2)]
        add("qty", (canon, round(to_num(m.group(1)) * factor, 3)), m)
    for m in WEEKDAY.finditer(t):    add("weekday", m.group(1), m)
    return sorted(facts, key=lambda f: f[0])


def pretty(kind, v):
    if kind == "date":
        return f"{v[1]} {MONTH_NAME[v[0]]}"
    if kind == "duration":
        for unit, mins in (("day", 1440), ("hour", 60), ("minute", 1)):
            if v >= mins and v % mins == 0:
                n = int(v // mins)
                return f"{n} {unit}{'s' if n != 1 else ''}"
        return f"{v:g} minutes"
    if kind == "qty":
        return f"{v[1]:g} {v[0]}"
    if kind == "money":
        return f"amount {v:g}"
    if kind == "percent":
        return f"{v:g}%"
    return str(v)


def _issue(type_, level, reason, kind):
    return {"type": type_, "level": level, "reason": reason, "kind": kind}


def _restrict(seq, common):
    left, out = Counter(common), []
    for x in seq:
        if left[x] > 0:
            out.append(x)
            left[x] -= 1
    return out


def check(source, candidate):
    """Compare critical facts. Returns a list of issues (empty list = no problems found)."""
    sf, cf = extract_facts(source), extract_facts(candidate)
    issues = []

    for kind in sorted({k for _, k, _ in sf + cf}):
        s = Counter(v for _, k, v in sf if k == kind)
        c = Counter(v for _, k, v in cf if k == kind)
        missing, extra = s - c, c - s
        if not missing and not extra:
            continue
        m = ", ".join(pretty(kind, v) for v in missing.elements())
        e = ", ".join(pretty(kind, v) for v in extra.elements())
        if missing and extra:
            issues.append(_issue("wrong_value", "critical",
                                f"The original says {m}, this version says {e}.", kind))
        elif missing:
            level = "warn" if kind == "weekday" else "critical"
            issues.append(_issue("omission", level,
                                f"The original mentions {m}, this version does not.", kind))
        else:
            issues.append(_issue("addition", "critical",
                                f"This version adds {e}, which is not in the original.", kind))

    sn, cn = len(NEG.findall(_clean(source))), len(NEG.findall(_clean(candidate)))
    if sn != cn:
        issues.append(_issue("negation_mismatch", "critical",
                            f"The original has {sn} negation word(s), this version has {cn}.", "negation"))

    lost = set(COND.findall(_clean(source))) - set(COND.findall(_clean(candidate)))
    if lost:
        issues.append(_issue("condition_dropped", "warn",
                            f"The original uses {', '.join(sorted(lost))}, which this version does not.", "condition"))

    s_seq, c_seq = [(k, v) for _, k, v in sf], [(k, v) for _, k, v in cf]
    common = Counter(s_seq) & Counter(c_seq)
    if _restrict(s_seq, common) != _restrict(c_seq, common):
        issues.append(_issue("order_changed", "warn",
                            "The facts appear in a different order from the original.", "order"))
    return issues


if __name__ == "__main__":
    src = "You must pay within 14 days or a late fee of £25 applies."
    for cand in ["Pay within two weeks or a £25 late fee applies.",
                "Pay within 30 days or a £25 late fee applies.",
                "Pay within 14 days."]:
        print(cand, "->", [(i["type"], i["reason"]) for i in check(src, cand)])



# --------- OUTPUT ----------
# Pay within two weeks or a £25 late fee applies. -> []
# Pay within 30 days or a £25 late fee applies. -> [('wrong_value', 'The original says 14 days, this version says 30 days.')]
# Pay within 14 days. -> [('omission', 'The original mentions amount 25, this version does not.')]