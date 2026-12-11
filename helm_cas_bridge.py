"""helm_cas_bridge.py -- the bridge between HELM's two halves: the job that the CTT was made for.

    "a nexus between HELM recipe brain and the neural network so the model wouldn't sound so robotic and talk in
     formulas, but still had the abilities to say I don't know in various ways and output exact math: a meld between
     deterministic and stochastic reasoning" (the owner, 10 December 2026)

The big brain is good with words and bad at sums. So it only writes the working down, as a tiny program, one step a row.
This file is the compiler for it, and the judge of what comes out on the other side:

    work_out()  checks the program, and refuses it when something is wrong with it: a number or a time that nobody gave,
                a time added to a price, a step that does not exist. Then it works it out exactly, in whole fractions.
    kept()      looks whether the exact answer really arrived in what HELM is about to say, however he puts it.
    slip()      finds a sum in what HELM is about to say that does not add up.

HELM says all of it in his own words. No guess ever crosses the bridge.
"""
from __future__ import annotations

import ast
import datetime
import math
import re
import secrets
from fractions import Fraction
from typing import Any, Dict, Iterator, List, Optional, Set, Tuple

Value = Tuple[str, Any]                     # what sort of thing it is, and exactly how much
#   number   a plain amount               clock    a time of day that somebody gave
#   share    a percentage                 moment   a time of day that was worked out
#   minutes  a length of time             day      a date
#   hours    so many hours, as a number   days     how many days from one date to another
#   months   a length of months           pick     drawn by chance
TIMES = ("clock", "moment")
MOST_BITS, MOST_TEXT = 4000, 12000          # nothing that anybody types may hold everybody else up


class Refused(Exception):
    """The program is wrong, so there is no answer. That is always better than a wrong one."""


# ------------------------------------------------------------------------------------------------ what people write
ONES = dict(zip("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(), range(20)))
TENS = dict(zip("twenty thirty forty fifty sixty seventy eighty ninety".split(), range(20, 100, 10)))
BIG = {"hundred": 100, "thousand": 1000, "grand": 1000, "million": 10 ** 6, "billion": 10 ** 9}
SHORT = {"k": 1000, "m": 10 ** 6, "mn": 10 ** 6, "bn": 10 ** 9, "dozen": 12, **BIG}
ALSO = {"half": "1/2 2", "halves": "1/2 2", "quarter": "1/4 4", "quarters": "1/4 3/4 4", "third": "1/3 3", "thirds": "1/3 2/3 3", "fifth": "1/5 5", "fifths": "1/5 5", "dozen": "12", "couple": "2", "pair": "2", "both": "2",
        "once": "1", "twice": "2", "double": "2", "doubled": "2", "triple": "3", "treble": "3", "fortnight": "14", "fortnightly": "14 26", "weekend": "2", "weekends": "2", "weekdays": "5", "decade": "10", "century": "100", "quarterly": "4 3"}
SIGNS = {"½": " and a half", "¼": " 1/4", "¾": " 3/4", "⅓": " 1/3", "⅔": " 2/3"}
ALWAYS = {Fraction(n) for n in (0, 1, 2, 7, 10, 12, 24, 30, 31, 52, 60, 100, 365, 720, 1000, 1440)}      # how many days in a week, and so on
UNITS = tuple((re.compile(p, re.I), {Fraction(n) for n in ns.split()}) for p, ns in (         # what one thing is in another, if they speak of it
    (r"fahrenheit|celsius|centigrade|\bdegrees?\b|°|\d\s?[fc]\b", "32 5 9 1.8"), (r"\bf(?:ee|oo)t\b|\bft\b|\binch", "12 3 0.3048 3.28 3.281 2.54"), (r"\byards?\b", "3 36 0.9144 1760"),
    (r"\bmiles?\b|\bmph\b|\bkms?\b|\bkph\b|\bkilomet", "1.6 1.609 1.60934 1.609344 0.62 0.621 0.6214 0.621371 5280 1760"), (r"\bstones?\b|\bst\b", "14 6.35"), (r"\bpounds?\b|\blbs?\b|\bkgs?\b|\bkilos?\b", "16 2.2 2.205 2.2046 2.20462 0.4536 0.45359237"),
    (r"\bounces?\b|\boz\b", "16 28.35 28.3495 29.57"), (r"\bpints?\b|\bgallons?\b|\blit(?:re|er)s?\b|\bml\b|\bcups?\b|\bt(?:able|ea)spoons?\b|\btbsps?\b|\btsps?\b", "8 16 20 3 4 5 15 240 250 568 473 4.546 3.785"),
    (r"\bacres?\b|\bhectares?\b", "4046.86 4047 2.471 10000 43560"), (r"\bleap\b", "366 365.25"), (r"\bcirc|\bround\b|\bradius|\bdiameter", "3.14 3.1416 3.14159 3.141592653589793"), (r"\bcalories?\b|\bkcal\b|\bkj\b", "4 9 4.184 7700 3500"),
    (r"\bmon\w* ?(?:to|-|–|till?|until|through) ?fri", "5"), (r"\bseconds?\b|\bsecs?\b", "3600")))
SMALL = re.compile(r"(?:\b|\d)(?:cm|mm|grams?|g|mg|ml|cl|p|pence|pennies|cents?|millimet|centimet)\b", re.I)
NAMED_DAY = re.compile(r"\b(?:today|tomorrow|yesterday|tonight|weeks?|weekend|months?|years?|christmas|xmas|new year.?s?|easter|halloween|valentine.?s?|thanksgiving|birthday|(?:mon|tues|wednes|thurs|fri|satur|sun)days?)\b", re.I)
MONTHS = "january february march april may june july august september october november december".split()
CHANCE = re.compile(r"\b(?:coin|toss|flip|roll|dic?e|die|random\w*|shuffle|draw|drawn|raffle|lottery|lots|spin|heads|tails|straws?|hat|chance|lucky|any number|number between|tombola|sweepstake)\b", re.I)


def _clean(text: Any) -> str:
    """The same words, small and tidy, and never so long or so odd that reading them takes any time."""
    s = re.sub(r"\s+", " ", re.sub(r"[a-z]{25,}|\d{16,}", " ", str(text)[:MOST_TEXT].lower()))
    s = re.sub(r"(?<=\d)[,’'](?=\d{3}(?!\d))", "", s)
    for sign, part in SIGNS.items():
        s = s.replace(sign, part)
    return re.sub(r" +", " ", s)


def _worded(s: str) -> Set[Fraction]:
    """Numbers in words: "twenty-one", "a hundred and twenty", "two thousand"."""
    out: Set[Fraction] = set()
    total, now, going = 0, 0, False
    for w in re.findall(r"[a-z]+|[^\sa-z]", s.replace("-", " ")) + ["."]:
        if w in ONES or w in TENS:
            n = ONES[w] if w in ONES else TENS[w]
            if going and now % 100 and not (now % 100 >= 20 and now % 10 == 0 and 0 < n < 10):
                out.add(Fraction(total + now))
                total = now = 0
            now, going = now + n, True
        elif w == "hundred" and now < 1000:
            now, going = (now or 1) * 100, True
        elif w in BIG and w != "hundred" and total < 10 ** 12:
            total, now, going = total + (now or 1) * BIG[w], 0, True
        elif going and not (w == "and" and now % 100 == 0):
            out.add(Fraction(total + now))
            total, now, going = 0, 0, False
    return out


_HALF = re.compile(r"\b(?:(\d{1,6}|[a-z]{1,9}) )?(\d{1,6}|[a-z]{1,9}) and a half\b")


def numbers_in(text: Any) -> Set[Fraction]:
    """Every number that somebody wrote, in figures or in words."""
    s = _clean(text)
    out = {Fraction(x) for x in re.findall(r"\d+(?:\.\d+)?", s)} | {Fraction("0" + x) for x in re.findall(r"(?<![\d.])\.\d{1,6}\b", s)} | _worded(s)
    out |= {Fraction(int(a), int(b)) for a, b in re.findall(r"(?<![\d.])(\d{1,6}) ?/ ?(\d{1,6})", s) if int(b)}
    out |= {int(w) + Fraction(int(a), int(b)) for w, a, b in re.findall(r"(?<![\d.])(\d{1,6}) (?:and )?(\d{1,3})/(\d{1,3})\b", s) if int(b)}
    out |= {Fraction(x) * SHORT[w] for x, w in re.findall(r"(?<![\d.])(\d{1,9}(?:\.\d{1,6})?) ?(k|mn?|bn|hundred|thousand|grand|million|billion|dozen)\b", s)}
    out |= {Fraction(n) for w in re.findall(r"[a-z]+", s) if w in ALSO for n in ALSO[w].split()}
    for a, b in _HALF.findall(s):                               # two and a half, two hours and a half, time and a half
        n = next((Fraction(x) if x.isdigit() else Fraction(ONES.get(x, TENS.get(x, 0))) for x in (b, a) if x and (x.isdigit() or x in ONES or x in TENS)), Fraction(1))
        out.add(n + Fraction(1, 2))
    return out


_WEEK = "mon tue wed thu fri sat sun".split()
_DAYS = re.compile(r"\b(mon|tue|wed|thu|fri|sat|sun)[a-z]{0,6}\s?(?:to|till?|until|through|thru|-|\u2013)\s?(mon|tue|wed|thu|fri|sat|sun)[a-z]{0,6}\b", re.I)


def _days_in(text: Any) -> Set[Fraction]:
    """Monday to Thursday is four days."""
    return {Fraction((_WEEK.index(b) - _WEEK.index(a)) % 7 + 1) for a, b in _DAYS.findall(str(text).lower())}


def shares_in(text: Any) -> Set[Fraction]:
    """What "15 percent" lets somebody write in a sum: 0.15, 1.15 and 0.85."""
    s = _clean(text)
    pc = {Fraction(x) for x in re.findall(r"(?<![\d.])(\d{1,6}(?:\.\d{1,4})?) ?(?:%|per ?cent|pct\b|pc\b)", s)}
    pc |= {n for words in re.findall(r"\b((?:[a-z]{2,9}[ -]){1,3})per ?cent", s) for n in _worded(words)}
    return {f for p in pc for f in (p / 100, 1 + p / 100, 1 - p / 100)}


_HOUR = r"(\d{1,2}|noon|midday|midnight|" + "|".join(list(ONES)[1:13]) + ")"
_MIN = r"(\d{1,2}|(?:a )?quarter|half|twenty[ -]five|" + "|".join([*list(ONES)[1:], *TENS]) + ")"
_LATE = r"((?:twenty|thirty|forty|fifty)(?:[ -](?:" + "|".join(list(ONES)[1:10]) + r"))?|oh[ -](?:" + "|".join(list(ONES)[1:10]) + ")|" + "|".join(list(ONES)[10:]) + ")"
NOON = re.compile(r"\b(?:noon|midday|midnight|lunchtime)\b", re.I)
_AFTER = re.compile(r"(?: ?o.?clock)?(?: ?(a\.?m\b|p\.?m\b)| (?:in the |this |at |tomorrow |every )?(morning|afternoon|evening|night|tonight)\b)")
_SPOKEN = (re.compile(r"(?<![\d.:])(\d{1,2}) ?[:.h] ?([0-5]\d)(?!\d)"), re.compile(r"(?<![\d.,£$€:])([01]\d|2[0-4])([0-5]\d)(?![\d.])"), re.compile(rf"\b{_HOUR}[ -]{_LATE}\b"), re.compile(rf"\bhalf {_HOUR}\b"),
           re.compile(rf"\b{_MIN} ?(?:minutes? |mins? )?(past|after|to|before|till?|of) {_HOUR}\b"), re.compile(rf"\b{_HOUR}(?!\d)"))


def _small(w: str) -> int:
    w = w.strip()
    return int(w) if w.isdigit() else 15 if "quarter" in w else 30 if w == "half" else 12 if NOON.fullmatch(w) else int(max(_worded(w), default=Fraction(0)))


def _mentions(text: Any) -> Iterator[Tuple[int, int, str]]:
    """Every time of day that somebody wrote, in any of the ways that people write it: hour, minutes, and which half of
    the day, if they said."""
    s = _clean(text)
    for k, pattern in enumerate(_SPOKEN):
        for m in pattern.finditer(s):
            if k in (0, 1):
                h, mins = int(m[1]), int(m[2])                  # 6:40, 1830
            elif k == 2:
                h, mins = _small(m[1]), _small(m[2])            # six forty
            elif k == 3:
                h, mins = _small(m[1]), 30                      # half six
            elif k == 4:                                        # twenty past six, a quarter to seven
                h, mins = (_small(m[3]), _small(m[1])) if m[2] in ("past", "after") else ((_small(m[3]) or 12) - 1, 60 - _small(m[1]))
            else:
                h, mins = _small(m[1]), 0
            if not (0 <= h <= 24 and 0 <= mins < 60):
                continue
            a, to = _AFTER.match(s, m.end()), k == 4 and m[2] not in ("past", "after")
            said = (a[1] or a[2]).replace(".", "") if a else ("pm" if to else "am") if "midnight" in m[0] else ("am" if to else "pm") if re.search("noon|midday", m[0]) else ""
            yield h, mins, "pm" if said in ("pm", "afternoon", "evening", "tonight") or (said == "night" and 5 < h < 12) else "am" if said else ""


def times_in(text: Any) -> Set[int]:
    """The same times, on a clock of twelve hours."""
    return {(h * 60 + m) % 720 for h, m, _ in _mentions(text)} | ({0} if NOON.search(str(text)[:MOST_TEXT]) else set())


def halves_in(text: Any) -> Dict[int, Set[str]]:
    """Which half of the day they said for each of them, when they said it."""
    out: Dict[int, Set[str]] = {}
    for h, m, half in _mentions(text):
        if half:
            out.setdefault((h * 60 + m) % 720, set()).add(half)
    return out


_AMOUNT = r"(\d{1,6}(?:\.\d{1,4})?|half an?|(?:a )?quarter of an|three[ -]quarters of an|an?|(?:" + "|".join(TENS) + ")(?:[ -](?:" + "|".join(list(ONES)[1:10]) + "))?|" + "|".join(sorted(ONES, key=len, reverse=True)) + ")"
_SPAN = re.compile(rf"(?<![\w.]){_AMOUNT}( and a (?:half|quarter))?[ -]?(weeks?|days?|hours?|hrs?|h|minutes?|mins?|m|seconds?|secs?|s)(?![a-z])( and (?:a (?:half|quarter)|three quarters))?")
_BARE_MINUTES = re.compile(rf"(?<![\w.]){_AMOUNT} ?(?:hours?|hrs?|h) ?(?:and )?(\d{{1,2}}|{_LATE[1:-1]})\b(?! ?(?:hours?|hrs?|minutes?|mins?|m\b|seconds?|secs?))")
EACH = {"w": 10080, "d": 1440, "h": 60, "m": 1, "s": Fraction(1, 60)}


def _amount(a: str) -> Fraction:
    return Fraction(a) if a[0].isdigit() else Fraction(1, 2) if a.startswith("half") else Fraction(3, 4) if a.startswith("three") and "quarter" in a else Fraction(1, 4) if "quarter" in a else Fraction(1) if a in ("a", "an") else max(_worded(a), default=Fraction(0))


def lengths_in(text: Any) -> Set[Fraction]:
    """Every length of time that somebody wrote, in minutes."""
    s, out, end, run = re.sub(r"(?<=[a-z])(?=\d)", " ", _clean(text)), set(), -9, Fraction(0)      # 5h15m
    for m in _SPAN.finditer(s):
        more = m[2] or m[4] or ""
        n = _amount(m[1]) + (Fraction(1, 2) if "half" in more else Fraction(3, 4) if "three" in more else Fraction(1, 4) if "quarter" in more else 0)
        mins = n * EACH[m[3][0]]
        run = run + mins if end > 0 and re.fullmatch(r" ?,? ?(?:and )?", s[end:m.start()]) else mins       # one hour and twenty minutes
        out |= {mins, run}
        end = m.end()
    out |= {_amount(m[1]) * 60 + _small(m[2]) for m in _BARE_MINUTES.finditer(s)}                  # an hour twenty
    return out


# ------------------------------------------------------------------------------------------------ the compiler
def _bare(v: Value) -> Value:
    return ("number", v[1]) if v[0] in ("share", "hours", "days") else v


def _same(a: Value, b: Value) -> None:
    if a[0] != b[0]:
        raise Refused(f"{a[0]} and {b[0]} do not go together")


def _size(v: Value) -> Value:
    if isinstance(v[1], Fraction) and max(v[1].numerator.bit_length(), v[1].denominator.bit_length()) > MOST_BITS:
        raise Refused("that is too big a number")
    return v


def _plus(a: Value, b: Value) -> Value:
    if b[0] == "share" and a[0] != "share":                     # 80 + 15% is 92
        a = _bare(a)
        if a[0] not in ("number", "minutes", "months"):
            raise Refused(f"a percentage of {a[0]} means nothing")
        return a[0], a[1] * (1 + b[1])
    if a[0] == b[0] in ("share", "hours", "days"):
        return a[0], a[1] + b[1]
    for x, y in ((a, b), (b, a)):
        if x[0] in (*TIMES, "minutes") and y[0] == "hours":
            return _plus(x, ("minutes", y[1] * 60))
    a, b = _bare(a), _bare(b)
    for x, y in ((a, b), (b, a)):
        if x[0] in TIMES and y[0] in ("minutes", "number"):
            return "moment", x[1] + y[1]
        if x[0] == "day" and (y[0] == "number" or y[0] == "minutes" and y[1] % 1440 == 0):
            n = y[1] if y[0] == "number" else y[1] / 1440
            if n.denominator != 1:
                raise Refused("a date and a part of a day do not go together")
            return "day", x[1] + n
        if x[0] == "day" and y[0] == "months" and y[1].denominator == 1:
            d = datetime.date.fromordinal(int(x[1]))
            years, month = divmod(d.year * 12 + d.month - 1 + int(y[1]), 12)
            last = (datetime.date(years + (month == 11), (month + 1) % 12 + 1, 1) - datetime.timedelta(days=1)).day
            return "day", Fraction(datetime.date(years, month + 1, min(d.day, last)).toordinal())
        if x[0] == "minutes" and y[0] == "number":
            return "minutes", x[1] + y[1]
    _same(a, b)
    if a[0] not in ("number", "minutes", "months"):
        raise Refused("two times of day cannot be added up")
    return a[0], a[1] + b[1]


def _minus(a: Value, b: Value) -> Value:
    if a[0] in TIMES and b[0] in TIMES:
        d = a[1] - b[1]
        near = (d + 720) % 1440 - 720
        if "moment" in (a[0], b[0]) and -240 < near < 0 and d < 0:
            return "minutes", near                              # he gets there a quarter of an hour after the train has gone
        return "minutes", d % 1440 if d < 0 else d              # but from ten at night to one in the morning is three hours
    if a[0] == b[0] == "day":
        return "days", a[1] - b[1]
    if b[0] not in ("number", "minutes", "months", "share", "hours", "days"):
        raise Refused(f"{b[0]} cannot be taken from {a[0]}")
    return _plus(a, (b[0], -b[1]))


def _times(a: Value, b: Value) -> Value:
    a, b = _bare(a), _bare(b)
    if "number" not in (a[0], b[0]) or not {a[0], b[0]} <= {"number", "minutes", "months"}:
        raise Refused(f"{a[0]} times {b[0]} means nothing")
    return (b[0] if a[0] == "number" else a[0]), a[1] * b[1]


def _over(a: Value, b: Value) -> Value:
    a, b = _bare(a), _bare(b)
    if a[0] not in ("number", "minutes", "months") or b[0] not in (a[0], "number"):
        raise Refused(f"{a[0]} divided by {b[0]} means nothing")
    if not b[1]:
        raise Refused("nothing can be shared among nobody")
    if a[0] == "minutes" and b == ("number", 60):
        return "hours", a[1] / 60                               # so many hours
    return ("number" if a[0] == b[0] else a[0]), a[1] / b[1]


def _power(a: Value, b: Value) -> Value:
    a, b = _bare(a), _bare(b)
    if (a[0], b[0]) != ("number", "number") or b[1].denominator != 1 or abs(b[1]) > 600 or a[1].denominator.bit_length() > 40 or abs(a[1]) > 10 ** 9 or (abs(a[1]) >= 10 and abs(b[1]) > 12) or (not a[1] and b[1] < 0):
        raise Refused("that is too big a power")
    return "number", a[1] ** int(b[1])


def _rest(a: Value, b: Value) -> Value:
    a, b = _bare(a), _bare(b)
    if a[0] not in ("number", "minutes") or b[0] not in ("number", "minutes") or not b[1]:
        raise Refused("nothing can be left over from that")
    return a[0], a[1] % b[1]


def _whole(a: Value, b: Value) -> Value:
    sort, n = _over(a, b)
    return sort, n // 1


SIGN = {ast.Add: _plus, ast.Sub: _minus, ast.Mult: _times, ast.Div: _over, ast.Pow: _power, ast.Mod: _rest, ast.FloorDiv: _whole}
NICK = {"max": "most", "min": "least", "sum": "total", "ceil": "up", "floor": "down", "round": "nearest", "avg": "average", "mean": "average", "choice": "pick", "dice": "roll", "len": "letters"}


def _by_sixty(x: Any) -> bool:
    return isinstance(x, ast.BinOp) and isinstance(x.op, ast.Mult) and any(isinstance(y, ast.Constant) and y.value == 60 for y in (x.left, x.right))


_DOTTED = re.compile(r"(?<![\d.,:\u00a3$\u20ac])(\d{1,2})\.([0-5]\d)(?![\d.,]|\s?(?:%|kg|g\b|km|m\b|cm|l\b|euros?|pounds?|dollars?|each|an hour))", re.I)
_TIMED = re.compile(r"(?<![\d.])\d{1,2}\.[0-5]\d\s?(?:am|pm|a\.m|p\.m|o.clock)", re.I)
_NAMED = re.compile(r"\b(mon|tue|wed|thu|fri|sat|sun)[a-z]{0,6},? (?:the )?(\d{1,2})(?:st|nd|rd|th)?\b(?! ?(?:am|pm|o.clock|:|\.\d))", re.I)


class _Run:
    """One program: it goes through it row by row."""

    def __init__(self, known: Dict[str, Value], told: str, today: int, now: Optional[int] = None, own: str = "", x: Optional[Fraction] = None) -> None:
        self.known, self.told, self.today, self.now, self.given, self.x, self.lack = known, told[:MOST_TEXT], today, now, set(), x, ""
        told = self.told
        self.times, self.halves, self.lengths = times_in(told), halves_in(told), lengths_in(told)
        self.allowed = numbers_in(told) | shares_in(told) | ALWAYS | self.lengths | {x / 60 for x in self.lengths}
        some = sorted(numbers_in(own))[:20]                      # away 10 of the 30 days: here for 20
        self.allowed |= {n for a in some for b in some if a != b for n in (a + b, a - b, a * b, *([a / b] if b else []))} | _days_in(own)
        for pattern, numbers in UNITS:
            if pattern.search(told):
                self.allowed |= numbers
        self.clocks = {Fraction(f"{h}.{m}") for h, m in _DOTTED.findall(told)} if _TIMED.search(told) else set()      # 7.40am, and 10.25 beside it
        self.weekdays = {(int(d), _WEEK.index(w[:3].lower())) for w, d in _NAMED.findall(told)}
        if SMALL.search(told):                                  # 45 cm is 0.45 of a metre
            some = list(numbers_in(told))[:200]
            self.allowed |= {n / d for n in some for d in (100, 1000)} | {n * d for n in some for d in (100, 1000)}

    def run(self, expr: str) -> Value:
        s, self.vars, self.bare = expr.strip()[:600], {}, set()
        s = s.replace("×", "*").replace("÷", "/").replace("−", "-").replace("^", "**").replace("’", "'")
        names = sorted(self.known, key=len, reverse=True)

        def put(b: str, name: str) -> str:
            """ "dinner time" is one thing, although it is two words."""
            spelt, key = r"[\s_]+".join(map(re.escape, re.split(r"[\s_]+", name))), f"v{len(self.vars)}_"
            b, hits = re.subn(rf"(?<!\w){spelt}(?!\w|\s*\()", f" {key} ", b, flags=re.I)
            if hits:
                self.vars[key] = self.known[name]
                if name in self.given:
                    self.bare.add(key)
            return b

        for name in names:                                      # "John's share": before anything is taken for a quotation
            if "'" in name or '"' in name:
                s = put(s, name)
        bits = re.split(r"('[^']*'|\"[^\"]*\")", s)             # what is in quotes is left alone
        for i in range(0, len(bits), 2):
            b = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", bits[i])
            for name in names:
                b = put(b, name)
            b = re.sub(r"(?<![\w:.])(\d{1,2}:\d{2})(?:\s?(am|pm))?\b", lambda m: f"clock('{m[1]}{m[2] or ''}')", b, flags=re.I)
            b = re.sub(r"(\d+(?:\.\d+)?)\s?%\s?of\b", r"pct(\1) *", re.sub(r"[£$€₹¥](?=\s?\d)", "", b), flags=re.I)
            b = re.sub(r"(\d+(?:\.\d+)?)\s?%(?!\s?[\w(])", r"pct(\1)", b)
            bits[i] = re.sub(r"(\d+(?:\.\d+)?)\s?(hour|minute|hr|min)s?\b(?!\s?\()", lambda m: f"{'hours' if m[2][0] == 'h' else 'minutes'}({m[1]})", b)
        try:
            tree = ast.parse("".join(bits).strip(), mode="eval")
        except (SyntaxError, ValueError, RecursionError, MemoryError):
            raise Refused("that is not a sum") from None
        nodes = list(ast.walk(tree))
        if len(nodes) > 90:
            raise Refused("that sum is too long")
        self.parted = any(isinstance(x, ast.BinOp) and isinstance(x.op, ast.Div) for x in nodes) and not any(_by_sixty(x) for x in nodes)
        return self.one(tree.body)                              # miles shared out over miles an hour are hours, and nobody said so

    def unit(self, x: Any) -> Set[int]:
        """A bare number beside a time: did they say so many minutes (1), or so many hours (60)?"""
        if isinstance(x, ast.Constant) or (isinstance(x, ast.Name) and x.id in self.bare):
            n = Fraction(str(x.value)) if isinstance(x, ast.Constant) else self.vars[x.id][1]
            return {u for u in (1, 60) if n * u in self.lengths}
        if isinstance(x, ast.UnaryOp):
            return self.unit(x.operand)
        if _by_sixty(x):
            return {1}
        if isinstance(x, ast.BinOp) and isinstance(x.op, ast.Mult):
            return self.unit(x.left) | self.unit(x.right)
        if isinstance(x, ast.BinOp) and isinstance(x.op, (ast.Add, ast.Sub)):
            return self.unit(x.left) & self.unit(x.right)
        return set()

    def one(self, x: Any, free: bool = False) -> Value:
        if isinstance(x, ast.Constant) and isinstance(x.value, (int, float)) and not isinstance(x.value, bool):
            n = Fraction(str(x.value))
            if n in self.clocks and not free:
                raise Refused(f"{x.value} is a time of day: write clock('{int(n)}:{int(n * 100 % 100):02d}') for it")
            if n not in self.allowed and not free:
                raise Refused(f"nobody said {x.value}")         # never a number that nobody gave
            return "number", n
        if isinstance(x, ast.Name):
            if x.id in self.vars:
                return self.vars[x.id]
            word = x.id.lower()
            if word in ("today", "tomorrow"):
                return "day", Fraction(self.today + (word == "tomorrow"))
            if word == "now" and self.now is not None:
                return "clock", Fraction(self.now)
            if self.x is not None and self.lack in ("", word) and re.fullmatch(r"[A-Za-z]\w{0,39}", x.id) and not re.fullmatch(r"v\d+_", x.id):      # something he has no number for: it stands open
                self.lack = word
                return "number", self.x
            raise Refused(f"there is no {x.id}")
        if isinstance(x, ast.UnaryOp) and isinstance(x.op, (ast.USub, ast.UAdd)):
            sort, n = _bare(self.one(x.operand, free))
            if sort not in ("number", "minutes", "months"):
                raise Refused("that cannot be below nothing")
            return sort, -n if isinstance(x.op, ast.USub) else n
        if isinstance(x, ast.BinOp) and type(x.op) in SIGN:
            a, b = self.one(x.left, free), self.one(x.right, free)
            if isinstance(x.op, (ast.Add, ast.Sub)):
                if a[0] in ("minutes", *TIMES) and b[0] == "number":
                    b = self.length(b, x.right)
                elif b[0] in ("minutes", *TIMES) and a[0] == "number":
                    a = self.length(a, x.left)
            return _size(SIGN[type(x.op)](a, b))
        if isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and not x.keywords:
            if x.func.id.lower() in self.known:
                raise Refused(f"{x.func.id} is a step, so write a sign after it")
            args = x.args[0].elts if len(x.args) == 1 and isinstance(x.args[0], (ast.List, ast.Tuple)) else x.args
            return _size(self.call(NICK.get(x.func.id.lower(), x.func.id.lower()), list(args)))
        raise Refused("that is not a sum")

    def length(self, v: Value, x: Any) -> Value:
        units = self.unit(x)
        if len(units) != 1:
            raise Refused(f"{_plain(v[1])} what? Write hours(...) or minutes(...) around it")
        return "minutes", v[1] * units.pop()

    @staticmethod
    def words(x: Any) -> str:
        if isinstance(x, ast.Constant) and isinstance(x.value, (str, int)) and not isinstance(x.value, bool):
            return str(x.value).strip()
        raise Refused("a word was expected")

    def call(self, name: str, args: List[Any]) -> Value:
        if name == "missing" and len(args) == 1 and self.x is not None:      # a number that nobody gave: it stands open
            self.words(args[0])
            return "number", self.x
        if name == "clock" and len(args) == 1:
            if isinstance(args[0], ast.Call):                   # clock(clock('18:30'))
                return self.one(args[0])
            m = re.fullmatch(r"(\d{1,2})(?:[:.](\d{2}))?\s*(am|pm)?", self.words(args[0]).lower())
            if not m or int(m[1]) > 24 or int(m[2] or 0) > 59:
                raise Refused("that is not a time of day")
            n = (int(m[1]) % 12 + 12 * (m[3] == "pm") if m[3] else int(m[1])) * 60 + int(m[2] or 0)
            if n % 720 not in self.times and n != self.now:
                raise Refused(f"nobody said {self.words(args[0])}")      # nor a time that nobody gave
            said = self.halves.get(n % 720, set())
            if not m[3] and int(m[1]) <= 12 and len(said) == 1:          # they said eleven at night, so it is not the morning
                n = n % 720 + 720 * ("pm" in said)
            return "clock", Fraction(n)
        if name in ("day", "date") and len(args) == 1:
            try:
                d = datetime.date.fromisoformat(self.words(args[0]))
            except ValueError:
                raise Refused("that is not a date") from None
            if d.toordinal() != self.today and d.day not in self.allowed and not NAMED_DAY.search(self.told):
                raise Refused(f"nobody said {d}")
            said = {w for n, w in self.weekdays if n == d.day}
            if said and d.weekday() not in said:
                raise Refused(f"{d} is a {d:%A}, and that is not what they said: try another year")
            return "day", Fraction(d.toordinal())
        if name == "letters" and len(args) in (1, 2):           # how many r's in strawberry
            word, letter = self.words(args[0]).lower(), self.words(args[1]).lower() if len(args) == 2 else ""
            if word not in self.told.lower() or (args[1:] and len(letter) != 1):
                raise Refused("that word is not in the message")
            return "number", Fraction(word.count(letter) if letter else sum(c.isalpha() for c in word))
        if name in ("pick", "shuffle", "coin", "flip", "roll", "between"):      # a real draw, not the big brain's favourite
            return self.draw(name, args)
        vals = [_bare(self.one(x)) for x in args]
        if not vals:
            raise Refused(f"there is nothing in {name}()")
        sort, n = vals[0]
        if name == "pct" and sort == "number":
            return "share", n / 100
        if name in ("hours", "minutes", "days", "weeks") and len(vals) == 1:
            if sort == "minutes":
                return sort, n                                  # minutes(minutes(40)) is still forty minutes
            if sort == "number":
                return "minutes", n * {"minutes": 1, "hours": 60, "days": 1440, "weeks": 10080}[name]
        if name in ("months", "years") and len(vals) == 1 and sort == "number":
            return "months", n * (12 if name == "years" else 1)
        if name == "age" and len(vals) in (1, 2) and all(v[0] == "day" for v in vals):
            born, then = datetime.date.fromordinal(int(n)), datetime.date.fromordinal(int(vals[1][1]) if vals[1:] else self.today)
            return "number", Fraction(then.year - born.year - ((then.month, then.day) < (born.month, born.day)))
        if name in ("up", "down", "nearest") and sort in ("number", "minutes", "months"):
            step = Fraction(1)
            if len(vals) == 2 and vals[1][0] == "number" and 0 <= vals[1][1] <= 6 and vals[1][1].denominator == 1:
                step = Fraction(1, 10 ** int(vals[1][1]))       # round(x, 2): to the penny
            elif len(vals) != 1:
                raise Refused("that cannot be rounded")
            q = n / step
            out = step * (-(-q // 1) if name == "up" else q // 1 if name == "down" else (q + Fraction(1, 2)) // 1)
            return "hours" if self.one(args[0])[0] == "hours" else sort, out
        if name == "abs" and len(vals) == 1 and sort in ("number", "minutes"):
            return sort, abs(n)
        if name in ("sqrt", "root") and len(vals) == 1 and sort == "number" and 0 <= n < 10 ** 12:
            return "number", Fraction(math.isqrt(int(n * 10 ** 12)), 10 ** 6)
        if name in ("most", "least", "total", "average"):
            for v in vals[1:]:
                _same(("clock" if sort in TIMES else sort, 0), ("clock" if v[0] in TIMES else v[0], 0))
            if name in ("total", "average") and sort not in ("number", "minutes", "months"):
                raise Refused("times of day cannot be added up")
            ns = [v[1] for v in vals]
            return sort, max(ns) if name == "most" else min(ns) if name == "least" else sum(ns, Fraction(0)) / (len(ns) if name == "average" else 1)
        raise Refused(f"there is no {name}()")

    def draw(self, name: str, args: List[Any]) -> Value:
        if not CHANCE.search(self.told):
            raise Refused("they did not ask for chance, so choose for yourself")
        if name in ("coin", "flip") and not args:
            return "pick", secrets.choice(["heads", "tails"])
        if name in ("pick", "shuffle") and len(args) > 1:
            names = [self.words(x) for x in args]
            if name == "pick":
                return "pick", secrets.choice(names)
            secrets.SystemRandom().shuffle(names)
            return "pick", ", ".join(names)
        n = [int(v) for s, v in (self.one(x, free=True) for x in args) if s == "number" and v.denominator == 1]
        if name == "between" and len(n) == len(args) == 2 and n[0] < n[1]:
            return "pick", str(n[0] + secrets.randbelow(n[1] - n[0] + 1))
        if name == "roll" and len(n) == len(args) in (1, 2) and 1 < n[-1] <= 1000 and (len(n) == 1 or 0 < n[0] <= 20):
            return "pick", str(sum(1 + secrets.randbelow(n[-1]) for _ in range(n[0] if len(n) == 2 else 1)))
        raise Refused("that cannot be drawn")


# ------------------------------------------------------------------------------------------------ in words
def _near(n: Fraction) -> int:
    return int((n + Fraction(1, 2)) // 1)


def _plain(n: Fraction) -> str:
    if n.denominator == 1:
        return f"{n.numerator:,}"
    if abs(n) < Fraction(1, 1000):
        return f"{n.numerator:,} in {n.denominator:,}" if n.denominator < 10 ** 12 else f"{float(n):.3g}"
    if abs(n) < 1:
        s = f"{float(n):.6f}".rstrip("0")
        return s if Fraction(s) == n else f"about {float(n):.3g}"
    s = f"{float(n):,.2f}"
    return (s if (n * 10).denominator != 1 else s[:-1]) if (n * 100).denominator == 1 else f"about {s}"


def _money(n: Fraction) -> str:
    cents = _near(abs(n) * 100)                                 # to the nearest penny
    return ("-" if n < 0 else "") + (f"{cents // 100:,}.{cents % 100:02d}" if cents % 100 else f"{cents // 100:,}")


def _length(n: Fraction) -> str:
    if n < 0:
        return f"{_length(-n)} short"
    secs = _near(n * 60)
    k, secs = divmod(secs, 60)
    if k >= 2880 and k % 1440 == 0 and not secs:
        return f"{k // 1440} days"
    h, m = divmod(k, 60)
    return " ".join(p for p in (f"{h} hour{'s' * (h != 1)}" if h else "", f"{m} minute{'s' * (m != 1)}" if m or not (h or secs) else "", f"{secs} second{'s' * (secs != 1)}" if secs else "") if p)


def _clock(n: Fraction) -> str:
    day, mins = divmod(_near(n), 1440)
    h, m = divmod(mins, 60)
    return f"{h % 12 or 12}:{m:02d} {'PM' if h > 11 else 'AM'}" + ("" if day == 0 else " the next day" if day == 1 else " the day before" if day == -1 else f" {day} days later" if day > 0 else f" {-day} days before")


def say(kind: str, v: Value) -> str:
    """An exact answer, the way people write it."""
    sort, n = v
    if sort in TIMES:
        return _clock(n)
    if sort == "day":
        d = datetime.date.fromordinal(int(n))
        return f"{d:%A}, {d.day} {d:%B %Y}"
    if sort == "pick":
        return str(n)
    if sort in ("days", "months", "hours"):
        return f"{_plain(n)} {sort[:-1]}{'s' * (n != 1)}"
    if sort == "minutes":
        return _length(n)
    if sort == "share":
        return f"{_plain(n * 100)} percent"
    return _money(n) if kind == "money" else _plain(n)


# ------------------------------------------------------------------------------------------------ across and back
COUNTS = re.compile(r"(?:number of |how many |total )?(week|month|year|hour)s?\b", re.I)


MISSING = re.compile(r"\bmissing\s*\(\s*(['\"])([^'\"]{1,60})\1\s*\)", re.I)


def work_out(rows: Any, told: str, today: Optional[datetime.date] = None, why: Optional[List[str]] = None, now: Optional[int] = None, own: str = "") -> Optional[Dict[str, Any]]:
    """Run the little program. `rows` are [what it is, the sum, its kind]; `told` is what they said in this talk.
    Gives back the working in words and the exact answer; or nothing at all, when any of it is wrong."""
    sums = " ".join(str(r[1]) for r in rows if isinstance(r, list) and len(r) > 1) if isinstance(rows, list) else ""
    lacks = list(dict.fromkeys(m[2].strip() for m in MISSING.finditer(sums)))
    why = why if why is not None else []
    if "missing" not in sums.lower():
        one = _work_out(rows, told, today, why, now, own)
        m = re.fullmatch(r"there is no ([A-Za-z]\w{0,39})", why[-1]) if one is None and why else None
        if m is None:
            return one
        lacks = [m[1].replace("_", " ").strip()]                # he wrote down a thing that he has no number for
    if len(lacks) != 1 or not lacks[0]:
        why.append("only one number may be missing")
        return None
    # A recipe with one reagent missing: worked through for one, two and three of it, which shows exactly what each one of it does.
    runs = [_work_out(rows, told, today, why, now, own, Fraction(n)) for n in (1, 2, 3)]
    if any(r is None or r["value"][0] not in ("number", "minutes", "hours", "days", "share") or r["value"][0] != runs[0]["value"][0] for r in runs):
        why[:] = list(dict.fromkeys(why)) or ["it cannot be worked out without that"]
        return None
    kind, sort, (a, b, c) = runs[0]["kind"], runs[0]["value"][0], (r["value"][1] for r in runs)
    amount, name = (lambda n: say(kind, (sort, n))), lacks[0]
    if b - a == c - b and b != a:                               # so much for every one of it
        each, rest = b - a, a - (b - a)
        words = f"{amount(each)} for every one of {name}" + (f", and {amount(rest)} besides" if rest > 0 else f", less {amount(-rest)}" if rest < 0 else "")
    elif a - b == 3 * (b - c) and a != b:                       # shared out over it
        each, rest = 2 * (a - b), a - 2 * (a - b)
        words = f"{amount(each)}, divided by {name}" + (f", and {amount(rest)} besides" if rest > 0 else f", less {amount(-rest)}" if rest < 0 else "")
    else:
        why.append(f"it cannot be worked out without {name}")
        return None
    return {"words": words, "kind": kind, "value": (sort, each), "said": amount(each), "also": [], "lacks": name}


def _work_out(rows: Any, told: str, today: Optional[datetime.date] = None, why: Optional[List[str]] = None, now: Optional[int] = None, own: str = "", x: Optional[Fraction] = None) -> Optional[Dict[str, Any]]:
    if isinstance(rows, list) and 1 < len(rows) < 4 and all(isinstance(x, str) for x in rows):
        rows = [rows]                                           # one step, written without its own brackets
    if not isinstance(rows, list) or not 0 < len(rows) <= 14:
        return None
    known: Dict[str, Value] = {}
    lines: List[str] = []
    steps: List[Tuple[str, Value]] = []
    try:
        machine = _Run(known, str(told), (today or datetime.date.today()).toordinal(), now, str(own), x)
        for i, row in enumerate(rows):
            if not (isinstance(row, list) and len(row) in (2, 3) and all(isinstance(x, (str, int, float)) and not isinstance(x, bool) for x in row)):
                raise Refused("that is not a row")
            name, kind = re.sub(r"\s+", " ", str(row[0])).replace("’", "'").strip()[:60], str(row[2] if len(row) > 2 else "number").strip().lower()
            v, last, counted = machine.run(str(row[1])), i == len(rows) - 1, COUNTS.match(name.replace("_", " "))
            if v[0] == "days" and counted:
                raise Refused(f"{name} comes to {_plain(v[1])} days, and those are not {counted[1].lower()}s")
            if v[0] == "minutes" and kind == "money":
                raise Refused(f"{name} is a length of time and not money: divide the time by 60 first, for hours")
            if v[0] in ("number", "hours") and kind in ("minutes", "minute", "hours", "hour"):
                if v[0] == "number" and machine.parted:
                    raise Refused(f"{name} is {_plain(v[1])} what? Write hours(...) or minutes(...) around it")
                v = ("minutes", v[1] * (60 if v[0] == "hours" or kind[0] == "h" else 1))
            if last and kind == "whole" and v[0] in ("number", "days", "hours") and v[1].denominator != 1:
                raise Refused("a whole number was wanted: round it up or down")
            if name:
                known[name.lower()] = v
                (machine.given.add if re.fullmatch(r"\s*\d+(?:\.\d+)?\s*", str(row[1])) else machine.given.discard)(name.lower())
            lines.append(f"{name}: {say(kind, v)}")
            steps.append((kind, v))
    except (Refused, ValueError, OverflowError, ZeroDivisionError, RecursionError, TypeError, KeyError, AttributeError, MemoryError) as exc:
        if why is not None:
            why.append(str(exc))
        return None
    return {"words": "; ".join(lines), "kind": steps[-1][0], "value": steps[-1][1], "said": say(*steps[-1]), "also": steps[-3:-1]}


def kept(sum_: Dict[str, Any], answer: str) -> bool:
    """Did the exact answer arrive on the other side? It may be said in any of the ways that people say it."""
    sort, n = sum_["value"]
    s = _clean(answer)
    found = numbers_in(s)
    if sort == "pick":
        return Fraction(n) in found if str(n).isdigit() else all(re.search(rf"(?<!\w){re.escape(w.strip())}(?!\w)", s) for w in str(n).lower().split(","))
    if sort in TIMES:
        return bool({int(n // 1) % 720, int(-(-n // 1)) % 720} & times_in(s))
    if sort == "day":
        d = datetime.date.fromordinal(int(n))
        if re.search(rf"(?<!\d)0?{d.day}[/.-]0?{d.month}(?!\d)|(?<!\d)0?{d.month}[/.-]0?{d.day}(?!\d)", s):
            return True
        named = re.findall(r"\b(\d{1,2})(?:st|nd|rd|th)? (?:of )?(" + "|".join(MONTHS) + r")\b|\b(" + "|".join(MONTHS) + r") (?:the )?(\d{1,2})\b", s)
        if named:
            return any((int(a or e), b or c) == (d.day, f"{d:%B}".lower()) for a, b, c, e in named)
        return f"{d:%A}".lower() in s or bool(re.search(rf"\b{d.day}(?:st|nd|rd|th)\b", s))
    n = abs(n)
    if sort == "minutes":
        slack = Fraction(1) if n >= 60 else Fraction(1, 2) if n >= 20 else n / 40
        if n and n % 60 == 0 and re.search(r"\bhours?\b", s) and n / 60 in found:
            return True                                         # thirty-six paid hours
        short = {int(a) + Fraction(int(b), 60) for a, b in re.findall(r"(?<!\d)(\d{1,3}):([0-5]\d)(?!\d)", s)}      # 4:24 a kilometre
        return any(abs(x - n) < max(slack, Fraction(1, 100)) for x in (*lengths_in(s), *short)) or n in found
    if sort == "days" and (n * 1440 in lengths_in(s) or ("week" in s and n / 7 in found)):
        return True
    if not n:
        return 0 in found or bool(re.search(r"\b(?:none|nothing|zero|no|nobody)\b", s))
    money = sum_["kind"] == "money"
    slack = Fraction(1, 100) if money else max(n / 200, Fraction(1, 200) if n > 1 else Fraction(0)) if n.denominator != 1 else Fraction(0)
    if any(abs(x - n) <= slack or (x == Fraction(_near(n * 10), 10) and n > 1 and not money) for x in found):
        return True                                             # 2.7 will do for two and two thirds
    if n < 1 and n * 100 in found and re.search(r"\d ?(?:p|c)\b|penc|penn|cent", s):
        return True                                             # 50p
    if money and any(a + b / 100 == n for a, b in ((_amount(x), _amount(y)) for x, y in re.findall(r"\b(\d{1,6}|[a-z]{3,9}) (?:pounds?|dollars?|euros?|quid|bucks) (?:and )?(\d{1,2}|[a-z]{3,9})\b", s) if all(z.isdigit() or z in ONES or z in TENS for z in (x, y)))):
        return True                                             # twelve pounds fifty
    if n <= 1 and "%" in s + ("%" if "per" in s else "") and any(abs(x - n * 100) <= max(n, Fraction(1, 20)) for x in found):
        return True                                             # 12.5%
    return n < 1 and " in " in s and any(abs(x - 1 / n) <= 1 / n / 100 for x in found)      # one in eight


# ------------------------------------------------------------------------------------------------ what does not add up
_TOKEN = re.compile(r"[£$€₹¥]?\s?\d+(?:\.\d+)?(?:/\d+(?:\.\d+)?)?\s?%?|[a-zA-Z²³µ]+|\S")
_UNIT = set("kg g mg km m cm mm m² l ml cl hr hrs h min mins oz lb lbs ft p".split())
_NOT = set("and then plus times minus over per by of twice half double squared cubed root negative dozen".split())
_TURN = (60, 100, 1000, 24, 7, 12, 16, 14, 52, 365, 1440, 3600, 2.54)       # hours and minutes, pounds and pence


def _is_number(tok: str) -> bool:
    return any(c.isdigit() for c in tok) and not any(c.isalpha() for c in tok)


def _is_unit(tok: str) -> bool:
    return (tok.isalpha() and len(tok) > 2 and tok.lower() not in SHORT and tok.lower() not in _NOT) or tok.lower() in _UNIT


def _reading(tok: str) -> Tuple[Fraction, bool]:
    top, _, under = re.sub(r"[^\d./]", "", tok).strip(".").partition("/")
    return Fraction(top or 0) / (Fraction(under or 1) or 1), "%" in tok


def _value(seq: List[Any]) -> Optional[Fraction]:
    """What [(3, False, ""), "×", (35, False, "minutes")] comes to."""
    parts = {u for x in seq[::2] for u in x[2:] if u}
    if len(parts) > 1 and any(op in "+−" for op in seq[1::2]):
        return None                                             # two hours + thirty minutes
    sums: List[Any] = [(seq[0][0], seq[0][1])]
    ops: List[str] = []
    for op, (n, pc, *_) in zip(seq[1::2], seq[2::2]):
        if op in "+−":
            sums.append((n, pc))
            ops.append(op)
            continue
        a, apc = sums[-1]
        a, n = (a / 100 if apc else a), (n / 100 if pc else n)
        if op in "÷/" and not n:
            return None
        sums[-1] = (a * n if op in "×*of" else a / n, False)
    total, whole = sums[0][0] / 100 if sums[0][1] else sums[0][0], not sums[0][1]
    for op, (n, pc) in zip(ops, sums[1:]):
        n = (total * n / 100 if whole else n / 100) if pc else n          # 100 + 20% is 120
        total = total + n if op == "+" else total - n
    return total


def _ending(text: str) -> Tuple[Optional[Fraction], str]:
    """The sum that this piece of text ends with, such as "38 hours × £12.80", and what it comes to."""
    toks, seq = [t.strip() for t in _TOKEN.findall(text[-200:])], []
    i = len(toks)
    while True:
        unit = ""
        for _ in range(2):
            if i and _is_unit(toks[i - 1]):
                unit, i = toks[i - 1].lower(), i - 1
        if not i or not _is_number(toks[i - 1]):
            return None, ""
        seq.insert(0, (*_reading(toks[i - 1]), unit))
        i -= 1
        op = toks[i - 1].lower() if i else ""
        if op in ("×", "*", "÷", "/", "+", "−") or (op == "of" and i > 1 and "%" in toks[i - 2]):
            seq.insert(0, op)
            i -= 1
            continue
        break
    before, earlier = toks[i - 1].lower() if i else "", toks[i - 2] if i > 1 else ""
    stuck = _is_number(before) or before in (")", "]", "^", "√", "-", "–", "—", ".", ",", "~") or before in _NOT or (before == ":" and _is_number(earlier)) or (before.isalpha() and _is_number(earlier))
    alone = len(seq) == 1 and "/" not in toks[i]
    return (None, "") if stuck or alone else (_value(seq), " ".join(toks[i:]))


def _start(text: str) -> Tuple[List[Fraction], str]:
    """What this piece of text starts with: one number, or a sum."""
    toks = [t.strip() for t in _TOKEN.findall(text[:200])]
    sign, i, seq, out, first = 1, 0, [], [], ""
    if toks[:1] == ["−"]:
        sign, i = -1, 1
    while i < len(toks) and _is_number(toks[i]):
        tok, (n, pc) = toks[i], _reading(toks[i])
        i, unit = i + 1, ""
        for _ in range(2):
            if i < len(toks) and _is_unit(toks[i]):
                unit, i = toks[i].lower(), i + 1
        seq.append((n, pc, unit))
        if len(seq) == 1:
            nxt, far = toks[i] if i < len(toks) else "", any(_is_number(t) for t in toks[i + 1:i + 3])
            if nxt in (":", "^", "²", "³", "√", "–", "-") or _is_number(nxt) or nxt.lower() in SHORT or (far and (nxt.lower() == "and" or (nxt in (",", "(") and unit[:1] in ("h", "m")))) or (nxt.isalpha() and len(nxt) < 3 and nxt.lower() not in ("so", "or", "in", "to", "at", "of", "on", "if", "is", "as", "by", "a", "i")):
                return [], ""                                   # 4h 25m, 14:05, 3 million, 2x
            out, first = [sign * (n / 100 if pc else n)], tok
        if i < len(toks) and toks[i] in ("×", "*", "÷", "/", "+", "−"):
            seq.append(toks[i])
            i += 1
            continue
        break
    if len(seq) > 2 and len(seq) % 2:
        v = _value(seq)
        out += [v] if v is not None else []
    return out, first


def slip(answer: str) -> Optional[Tuple[str, str]]:
    """The first sum in the answer that does not add up: the sum as it stands, and what it really comes to."""
    try:
        return _slip(str(answer)[:MOST_TEXT])
    except (ValueError, OverflowError, ZeroDivisionError, IndexError):
        return None                                             # whatever it is, it is no sum


def _slip(answer: str) -> Optional[Tuple[str, str]]:
    s = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", re.sub(r"\d{16,}", " ", answer))
    for a, b in (("\\times", "×"), ("\\div", "÷"), ("\\approx", "≈"), ("**", ""), ("__", ""), ("~=", "≈"), ("==", "=")):
        s = s.replace(a, b)
    s = re.sub(r"(?m)^[ \t]*(?:[-*•–]|\d{1,3}[.)])[ \t]+", "", s)
    s = re.sub(r"(?<=[\w)%])[ \t]{1,3}[xX][ \t]{1,3}(?=[£$€]?\d)|(?<=\d)[xX](?=\d)", " × ", s)
    s = re.sub(r"(?<=\s)[-–−](?=\s?[£$€]?\d)|−", "−", s)
    for line in re.split(r"[\n;]|(?<=[a-z)])[.!?]\s|,\s(?!\d)", s):
        bits = re.split(r"([=≈])", line)
        for left, sign, right in zip(bits[0::2], bits[1::2], bits[2::2]):
            have, sum_ = _ending(left)
            if have is None:
                continue
            got, shown = _start(right)
            rough = sign == "≈" or bool(re.match(r"\s*(?:about|around|roughly|approx|~)", right, re.I))
            places = len(shown.split(".")[1].strip(" %")) if "." in shown else 0
            unit = Fraction(1, 10 ** places) / (100 if "%" in shown else 1)
            slack = max(abs(have) / 20, unit) if rough else unit if places else (Fraction(99, 100) if have.denominator != 1 else Fraction(0)) / (100 if "%" in shown else 1)
            if not got or any(abs(g - have) <= slack for g in got):
                continue
            turn = max(abs(have), abs(got[0])) / min(abs(have), abs(got[0])) if have and got[0] else Fraction(0)
            if any(abs(turn - Fraction(str(t))) < Fraction(str(t)) / 50 for t in _TURN):
                continue                                        # the same amount in another unit
            return f"{sum_} = {shown}", _plain(have).removeprefix("about ")
    return None
