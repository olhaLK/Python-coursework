from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, date
import math
import random
import re
import statistics as stats
import base64
import hashlib
import urllib.parse
import uuid
from typing import List, Tuple, Callable, Pattern, Any

BOT_NAME = "Bot"
DEFAULT_USER_NAME = "Me"

@dataclass
class Note:
    text: str
    ts: str


def _now_time() -> str:
    return datetime.now().strftime("%H:%M:%S")


def _now_date() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def _safe_eval(expr: str) -> Any:

    allowed = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
    allowed.update({
        "__builtins__": {},
        "abs": abs,
        "round": round,
        "min": min,
        "max": max,
        "pow": pow,
        "sum": sum,
    })
    return eval(expr, allowed, {})


class SimpleRuleBot:
    def __init__(self, user_name: str = DEFAULT_USER_NAME):
        self.user_name = user_name or DEFAULT_USER_NAME
        self.notes: List[Note] = []

        self.patterns: List[Tuple[Pattern[str], Callable]] = [
            (re.compile(r"^\s*(hello|hi|hey)\s*!?\s*$", re.I), self._reply_greeting),
            (re.compile(r"^\s*time\s*$", re.I), self._reply_time),
            (re.compile(r"^\s*(date|now)\s*$", re.I), self._reply_date_or_now),
            (re.compile(r"^\s*(help|thanks?)\s*$", re.I), self._reply_help),

            (re.compile(r"^\s*echo\s+(.+)$", re.I), self._cmd_echo),
            (re.compile(r"^\s*reverse\s+(.+)$", re.I), self._cmd_reverse),
            (re.compile(r"^\s*(upper|lower|title)\s+(.+)$", re.I), self._cmd_case),

            (re.compile(r"^\s*calc\s+(.+)$", re.I), self._cmd_calc),
            (re.compile(r"^\s*stats\s+(.+)$", re.I), self._cmd_stats),

            (re.compile(r"^\s*choosew\s+(.+)$", re.I), self._cmd_choose_weighted),
            (re.compile(r"^\s*choose\s+(.+)$", re.I), self._cmd_choose),
            (re.compile(r"^\s*pick\s+(\d+)\s+from\s+(.+)$", re.I), self._cmd_pick),
            (re.compile(r"^\s*flip(?:\s+(\d+))?\s*$", re.I), self._cmd_flip),
            (re.compile(r"^\s*roll\s+(\d*)d(\d+)([+-]\d+)?\s*$", re.I), self._cmd_roll),

            (re.compile(r"^\s*note\s+add\s+(.+)$", re.I), self._cmd_note_add),
            (re.compile(r"^\s*note\s+list\s*$", re.I), self._cmd_note_list),
            (re.compile(r"^\s*note\s+clear\s*$", re.I), self._cmd_note_clear),

            (re.compile(r"^\s*uuid(?:\s+(\d+))?\s*$", re.I), self._cmd_uuid),
            (re.compile(r"^\s*pass(?:\s+(\d+))?(?:\s+--digits)?(?:\s+--symbols)?\s*$", re.I), self._cmd_password),
            (re.compile(r"^\s*joke\s*$", re.I), self._cmd_joke),
            (re.compile(r"^\s*lorem(?:\s+(words|sentences))?\s+(\d+)\s*$", re.I), self._cmd_lorem),

            (re.compile(r"^\s*b64\s+encode\s+(.+)$", re.I), self._cmd_b64_encode),
            (re.compile(r"^\s*b64\s+decode\s+(.+)$", re.I), self._cmd_b64_decode),
            (re.compile(r"^\s*url\s+encode\s+(.+)$", re.I), self._cmd_url_encode),
            (re.compile(r"^\s*url\s+decode\s+(.+)$", re.I), self._cmd_url_decode),
            (re.compile(r"^\s*hash\s+(md5|sha1|sha256)\s+(.+)$", re.I), self._cmd_hash),
            (re.compile(r"^\s*json\s+pretty\s+(.+)$", re.I), self._cmd_json_pretty),
            (re.compile(r"^\s*json\s+min\s+(.+)$", re.I), self._cmd_json_min),
            (re.compile(r"^\s*regex\s+/(.+)/\s+on\s+(.+)$", re.I), self._cmd_regex_test),

            (re.compile(r"^\s*sort\s+(.+)$", re.I), self._cmd_sort),
            (re.compile(r"^\s*unique\s+(.+)$", re.I), self._cmd_unique),

            (re.compile(r"^\s*week\s*$", re.I), self._cmd_week),
            (re.compile(r"^\s*convert\s+([+-]?\d+(?:\.\d+)?)\s+([a-zA-Z]+)\s+to\s+([a-zA-Z]+)\s*$", re.I), self._cmd_convert_units),
        ]

    def _reply_greeting(self, _m, _t) -> str:
        return f"Hello, {self.user_name}! How can I help you today?"

    def _reply_time(self, _m, _t) -> str:
        return f"It's {_now_time()} now."

    def _reply_date_or_now(self, _m, _t) -> str:
        return f"Today is {_now_date()} (time {_now_time()})."

    def _reply_help(self, _m, _t) -> str:
        return (
            "I can answer simple commands.\n"
            "Try:\n"
            "- hello / hi / hey\n"
            "- time, date, now\n"
            "- echo <text>, reverse <text>, upper/lower/title <text>\n"
            "- calc <expr> (e.g., calc 2+3*4, calc (10-3)/7)\n"
            "- choose a | b | c ; choosew a:2 | b:5 | c:1\n"
            "- pick 2 from a, b, c, d\n"
            "- flip, flip 5 ; roll d6 ; roll 2d6+3\n"
            "- note add <text> / note list / note clear\n"
            "- uuid [n] ; pass [len] [--digits] [--symbols]\n"
            "- joke ; lorem words 20 ; lorem sentences 2\n"
            "- b64 encode/dec, url encode/dec, hash md5|sha1|sha256 <text>\n"
            "- json pretty <json> ; json min <json>\n"
            "- regex /pattern/ on <text>\n"
            "- sort a, c, b ; unique a, a, b\n"
            "- stats 1,2,3,4 ; week\n"
            "- convert 12 km to mi ; convert 100 f to c\n"
        )

    def _cmd_echo(self, m, _t) -> str:
        return m.group(1)

    def _cmd_reverse(self, m, _t) -> str:
        return m.group(1)[::-1]

    def _cmd_case(self, m, _t) -> str:
        op, text = m.group(1).lower(), m.group(2)
        if op == "upper":
            return text.upper()
        if op == "lower":
            return text.lower()
        return text.title()

    def _cmd_calc(self, m, _t) -> str:
        expr = m.group(1)
        try:
            val = _safe_eval(expr)
            return str(val)
        except Exception as e:
            return f"Error: {e}"

    def _cmd_stats(self, m, _t) -> str:
        raw = m.group(1)
        try:
            nums = [float(x.strip()) for x in re.split(r"[,\s]+", raw) if x.strip()]
            if not nums:
                return "No numbers."
            out = {
                "count": len(nums),
                "sum": sum(nums),
                "mean": stats.mean(nums),
                "median": stats.median(nums),
                "min": min(nums),
                "max": max(nums),
            }
            return ", ".join(f"{k}={v}" for k, v in out.items())
        except Exception as e:
            return f"Error: {e}"

    def _cmd_choose(self, m, _t) -> str:
        parts = [p.strip() for p in m.group(1).split("|") if p.strip()]
        return random.choice(parts) if parts else "Nothing to choose from."

    def _cmd_choose_weighted(self, m, _t) -> str:
        items = []
        weights = []
        for chunk in m.group(1).split("|"):
            chunk = chunk.strip()
            if not chunk:
                continue
            if ":" in chunk:
                name, w = chunk.split(":", 1)
                try:
                    items.append(name.strip())
                    weights.append(float(w.strip()))
                except Exception:
                    pass
            else:
                items.append(chunk)
                weights.append(1.0)
        if not items:
            return "Nothing to choose from."
        return random.choices(items, weights=weights, k=1)[0]

    def _cmd_pick(self, m, _t) -> str:
        n = int(m.group(1))
        items = [p.strip() for p in m.group(2).split(",") if p.strip()]
        if n <= 0 or not items:
            return "Nothing to pick."
        n = min(n, len(items))
        return ", ".join(random.sample(items, n))

    def _cmd_flip(self, m, _t) -> str:
        count = int(m.group(1) or "1")
        if count <= 1:
            return random.choice(["Heads", "Tails"])
        res = [random.choice(["Heads", "Tails"]) for _ in range(count)]
        return f"{count} flips: " + ", ".join(res)

    def _cmd_roll(self, m, _t) -> str:
        cnt = int(m.group(1) or "1")
        faces = int(m.group(2))
        mod = int(m.group(3) or 0)
        if cnt <= 0 or faces <= 0:
            return "Invalid dice."
        rolls = [random.randint(1, faces) for _ in range(cnt)]
        total = sum(rolls) + mod
        mod_str = f"{mod:+d}" if mod else ""
        return f"{cnt}d{faces}{mod_str}: " + ", ".join(map(str, rolls)) + f" (sum={sum(rolls)}{mod_str}={total})"

    def _cmd_note_add(self, m, _t) -> str:
        text = m.group(1).strip()
        self.notes.append(Note(text=text, ts=datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        return "Added."

    def _cmd_note_list(self, _m, _t) -> str:
        if not self.notes:
            return "No notes."
        return "\n".join(f"- [{n.ts}] {n.text}" for n in self.notes)

    def _cmd_note_clear(self, _m, _t) -> str:
        n = len(self.notes)
        self.notes.clear()
        return f"Cleared {n} notes."

    def _cmd_uuid(self, m, _t) -> str:
        n = int(m.group(1) or "1")
        n = max(1, min(n, 20))
        return "\n".join(str(uuid.uuid4()) for _ in range(n))

    def _cmd_password(self, m, text) -> str:
        length = 12
        digits = "--digits" in text
        symbols = "--symbols" in text

        mlen = re.search(r"pass\s+(\d+)", text, re.I)
        if mlen:
            try:
                length = max(4, min(128, int(mlen.group(1))))
            except Exception:
                pass

        alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
        if digits:
            alphabet += "0123456789"
        else:
            alphabet += "0123456789"
        if symbols:
            alphabet += "!@#$%^&*()-_=+[]{};:,.?/"

        return "".join(random.choice(alphabet) for _ in range(length))

    def _cmd_joke(self, _m, _t) -> str:
        jokes = [
            "Why do programmers prefer dark mode? Because light attracts bugs.",
            "There are 10 kinds of people: those who understand binary and those who don’t.",
            "A SQL query walks into a bar, walks up to two tables and asks: 'Can I join you?'",
        ]
        return random.choice(jokes)

    def _cmd_lorem(self, m, _t) -> str:
        mode = (m.group(1) or "words").lower()
        n = int(m.group(2))
        words = (
            "lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore "
            "et dolore magna aliqua ut enim ad minim veniam quis nostrud exercitation ullamco laboris nisi ut aliquip "
            "ex ea commodo consequat duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu "
            "fugiat nulla pariatur excepteur sint occaecat cupidatat non proident sunt in culpa qui officia deserunt "
            "mollit anim id est laborum"
        ).split()
        if mode == "sentences":
            out = []
            idx = 0
            for _ in range(max(1, min(n, 20))):
                take = random.randint(8, 14)
                chunk = [words[(idx + i) % len(words)] for i in range(take)]
                idx += take
                s = " ".join(chunk).capitalize() + "."
                out.append(s)
            return " ".join(out)
        else:
            n = max(1, min(n, 200))
            chunk = [random.choice(words) for _ in range(n)]
            return " ".join(chunk)

    def _cmd_b64_encode(self, m, _t) -> str:
        raw = m.group(1).encode("utf-8")
        return base64.b64encode(raw).decode("ascii")

    def _cmd_b64_decode(self, m, _t) -> str:
        try:
            data = base64.b64decode(m.group(1).encode("ascii"), validate=True)
            return data.decode("utf-8", errors="replace")
        except Exception as e:
            return f"Error: {e}"

    def _cmd_url_encode(self, m, _t) -> str:
        return urllib.parse.quote(m.group(1))

    def _cmd_url_decode(self, m, _t) -> str:
        return urllib.parse.unquote(m.group(1))

    def _cmd_hash(self, m, _t) -> str:
        algo = m.group(1).lower()
        text = m.group(2).encode("utf-8")
        if algo == "md5":
            return hashlib.md5(text).hexdigest()
        if algo == "sha1":
            return hashlib.sha1(text).hexdigest()
        return hashlib.sha256(text).hexdigest()

    def _cmd_json_pretty(self, m, _t) -> str:
        import json
        try:
            obj = json.loads(m.group(1))
            return json.dumps(obj, ensure_ascii=False, indent=2)
        except Exception as e:
            return f"Error: {e}"

    def _cmd_json_min(self, m, _t) -> str:
        import json
        try:
            obj = json.loads(m.group(1))
            return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        except Exception as e:
            return f"Error: {e}"

    def _cmd_regex_test(self, m, _t) -> str:
        pat = m.group(1)
        txt = m.group(2)
        try:
            rr = re.compile(pat)
            found = rr.findall(txt)
            if not found:
                return "No matches."
            if isinstance(found, list):
                return "Matches: " + ", ".join(map(str, found))
            return f"Match: {found}"
        except Exception as e:
            return f"Error: {e}"

    def _cmd_sort(self, m, _t) -> str:
        parts = [p.strip() for p in m.group(1).split(",") if p.strip()]
        return ", ".join(sorted(parts, key=lambda x: x.lower())) if parts else "Nothing to sort."

    def _cmd_unique(self, m, _t) -> str:
        parts = [p.strip() for p in m.group(1).split(",") if p.strip()]
        seen = set()
        out = []
        for p in parts:
            k = p.lower()
            if k not in seen:
                seen.add(k)
                out.append(p)
        return ", ".join(out) if out else "No items."

    def _cmd_week(self, _m, _t) -> str:
        return f"ISO week: {date.today().isocalendar().week}"

    def _cmd_convert_units(self, m, _t) -> str:
        val = float(m.group(1))
        u1 = m.group(2).lower()
        u2 = m.group(3).lower()

        length = {
            "mm": 0.001, "cm": 0.01, "m": 1.0, "km": 1000.0,
            "in": 0.0254, "ft": 0.3048, "yd": 0.9144, "mi": 1609.344
        }

        mass = {
            "g": 0.001, "kg": 1.0, "lb": 0.45359237, "oz": 0.028349523125
        }

        def conv_length(v, a, b):
            return v * length[a] / length[b]

        def conv_mass(v, a, b):
            return v * mass[a] / mass[b]

        def conv_temp(v, a, b):
            if a == b:
                return v

            if a == "c": kv = v + 273.15
            elif a == "f": kv = (v - 32) * 5/9 + 273.15
            elif a == "k": kv = v
            else: raise ValueError("Unknown unit")

            if b == "c": return kv - 273.15
            if b == "f": return (kv - 273.15) * 9/5 + 32
            if b == "k": return kv
            raise ValueError("Unknown unit")

        if u1 in length and u2 in length:
            res = conv_length(val, u1, u2)
            return f"{val} {u1} = {res:.6g} {u2}"
        if u1 in mass and u2 in mass:
            res = conv_mass(val, u1, u2)
            return f"{val} {u1} = {res:.6g} {u2}"
        if u1 in ("c","f","k") and u2 in ("c","f","k"):
            res = conv_temp(val, u1, u2)
            return f"{val} {u1.upper()} = {res:.6g} {u2.upper()}"

        return "Unsupported units. Length: mm,cm,m,km,in,ft,yd,mi; Mass: g,kg,lb,oz; Temp: C,F,K"

    def set_user_name(self, name: str):
        self.user_name = (name or "").strip() or DEFAULT_USER_NAME

    def get_response(self, text: str) -> str:
        for pattern, handler in self.patterns:
            m = pattern.search(text or "")
            if m:
                return handler(m, text)
        return f"I don't understand: {text}"
