"""Object label (from YOLO) -> what the person probably wants, in Swedish, via Claude.

Each new label is sent to Claude once, in the background, as soon as YOLO first sees it, and cached in
data/phrases.json, so asking is instant. Until Claude answers (or without a key) a built-in list is used.
Only the label text goes to Claude: never an image of the person.

The answer depends on the time of day (morning, day, evening, night): the phone in the evening means
"call my family", in the morning "read my messages". Each label is asked once per time of day; the demo can
pick the time of day on /look (keys 1 to 4, 0 = follow the clock).
"""

from __future__ import annotations

import json
import threading
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "phrases.json"
MODEL = "claude-opus-5-5"       # better patient-minded choices than Haiku; about 1 cent per new object, cached

# Time of day: key -> (label on the screen, what Claude is told about the moment)
TIMES = {
    "morgon": ("Morgon", "morgon, klockan är ungefär 07.30. Personen har nyss vaknat: frukost, medicin, toalett, tvätta sig, nyheter."),
    "dag":    ("Dag", "mitt på dagen, klockan är ungefär 13.00. Lunch, aktiviteter, besök, underhållning, vila."),
    "kvall":  ("Kväll", "kväll, klockan är ungefär 20.00. Familjen har slutat jobba, tv, varva ner, göra sig redo för natten."),
    "natt":   ("Natt", "natt, klockan är ungefär 03.00. Personen har vaknat i mörkret och det finns lite personal: vatten, ont, vända sig, toalett, oro, ljus."),
}


def clock_tod(hour: int | None = None) -> str:
    """Time of day from the clock."""
    h = datetime.now().hour if hour is None else hour
    if 5 <= h < 10:
        return "morgon"
    if 10 <= h < 18:
        return "dag"
    if 18 <= h < 23:
        return "kvall"
    return "natt"


BUILTIN = {
    "cup":        ("VATTEN", "koppen", "Vill du ha vatten?", "Jag är törstig. Kan jag få vatten?"),
    "bottle":     ("VATTEN", "flaskan", "Vill du ha vatten?", "Jag är törstig. Kan jag få vatten?"),
    "wine glass": ("VATTEN", "glaset", "Vill du ha vatten?", "Jag är törstig. Kan jag få vatten?"),
    "cell phone": ("TELEFON", "telefonen", "Vill du ha telefonen?", "Kan jag få min telefon?"),
    "remote":     ("TV", "fjärrkontrollen", "Vill du ändra på tv:n?", "Kan du hjälpa mig med tv:n?"),
    "book":       ("BOK", "boken", "Vill du läsa?", "Kan jag få min bok?"),
    "bowl":       ("MAT", "skålen", "Är du hungrig?", "Jag är hungrig. Kan jag få något att äta?"),
    "banana":     ("MAT", "bananen", "Vill du ha en banan?", "Kan jag få en banan?"),
    "apple":      ("MAT", "äpplet", "Vill du ha ett äpple?", "Kan jag få ett äpple?"),
    "orange":     ("MAT", "apelsinen", "Vill du ha en apelsin?", "Kan jag få en apelsin?"),
    "sandwich":   ("MAT", "smörgåsen", "Är du hungrig?", "Jag är hungrig. Kan jag få en smörgås?"),
    "toilet":     ("TOALETT", "toaletten", "Vill du gå på toaletten?", "Jag behöver gå på toaletten."),
    "clock":      ("KLOCKA", "klockan", "Vill du veta vad klockan är?", "Vad är klockan?"),
    "teddy bear": ("NALLE", "nallen", "Vill du ha nallen?", "Kan jag få min nalle?"),
    "scissors":   ("SAX", "saxen", "Vill du ha saxen?", "Kan jag få saxen?"),
    "toothbrush": ("TANDER", "tandborsten", "Vill du borsta tänderna?", "Jag vill borsta tänderna."),
    "backpack":   ("VASKA", "väskan", "Vill du ha din väska?", "Kan jag få min väska?"),
    "handbag":    ("VASKA", "väskan", "Vill du ha din väska?", "Kan jag få min väska?"),
    "umbrella":   ("UT", "paraplyet", "Vill du gå ut?", "Jag vill gå ut en stund."),
    "person":     ("PERSONAL", "personen", "Vill du att någon kommer?", "Kan du komma hit?"),
}

SCHEMA = {
    "type": "object",
    "properties": {
        "word": {"type": "string", "description": "ONE Swedish word for a tiny LED screen: UPPERCASE ASCII, max 8 letters, write Å/Ä as A and Ö as O, e.g. VATTEN"},
        "name_sv": {"type": "string", "description": "the object in Swedish with definite article, e.g. koppen"},
        "question_sv": {"type": "string", "description": "short yes/no question in Swedish to the person, e.g. Vill du ha vatten?"},
        "request_sv": {"type": "string", "description": "the request in first person, said aloud to a nurse, e.g. Jag är törstig. Kan jag få vatten?"},
        "menu_sv": {"type": "string", "description": "short question shown above the choices, e.g. Vad vill du med vattnet?"},
        "options": {
            "type": "array",
            "description": "exactly 3 different things the person may want with this object, most likely first",
            "items": {
                "type": "object",
                "properties": {
                    "word": {"type": "string", "description": "UPPERCASE ASCII, max 8 letters, for the LED screen, e.g. DRICKA"},
                    "label_sv": {"type": "string", "description": "1 to 3 words on a big button, e.g. Dricka"},
                    "request_sv": {"type": "string", "description": "first person, said aloud to a nurse, e.g. Jag vill dricka lite vatten."},
                },
                "required": ["word", "label_sv", "request_sv"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["word", "name_sv", "question_sv", "request_sv", "menu_sv", "options"],
    "additionalProperties": False,
}

PROMPT = """Du hjälper Blick, ett kommunikationshjälpmedel för en person som bara kan röra ögonen (t.ex. ALS).
En kamera har sett ett föremål vid sängen och personen tittar på det. Objektdetektorn kallar det: "{label}".
Tid på dygnet: {when}
Vad vill personen troligen just nu? Tänk på det vanligaste behovet (en kopp betyder ofta att hen är törstig och vill ha vatten).
Samma föremål betyder olika saker beroende på tiden: telefonen på morgonen kan vara att läsa meddelanden, på kvällen att
ringa familjen och säga godnatt. Låt tiden på dygnet styra word, question_sv, request_sv, menu_sv och options, mest troligt just nu först.
Skriv kort, vänligt och enkelt, på korrekt svenska med å, ä och ö i name_sv, question_sv och request_sv.
Ge också tre olika saker personen kan vilja med föremålet (options), t.ex. för vatten: Dricka, Fylla på, Ta bort.
Endast fälten word är ASCII utan å, ä, ö."""


def _builtin(label: str) -> dict:
    if label in BUILTIN:
        w, n, q, r = BUILTIN[label]
    else:
        w = "".join(c for c in label.upper().replace("Å", "A").replace("Ä", "A").replace("Ö", "O") if c.isalpha())[:8]
        n, q, r = label, f"Vill du ha {label}?", f"Kan jag få {label}?"
    return {"id": label, "word": w, "name_sv": n, "question_sv": q, "request_sv": r, "source": "inbyggd"}


class Phrases:
    def __init__(self):
        self.cache: dict[str, dict] = json.loads(CACHE.read_text()) if CACHE.exists() else {}
        self._pending: set[str] = set()
        self._lock = threading.Lock()
        self._client = None
        self.override: str | None = None      # demo: a picked time of day; None follows the clock
        try:
            import anthropic

            self._client = anthropic.Anthropic()
            self._anthropic = anthropic
        except Exception as e:
            print(f"[phrases] no Claude client ({e}); using the built-in list")

    # ---- time of day ----
    @property
    def tod(self) -> str:
        """The time of day in use: the one picked for the demo, else the clock's."""
        return self.override or clock_tod()

    def set_tod(self, tod: str | None) -> None:
        """Pick a time of day (a key of TIMES), or None to follow the clock."""
        if tod is not None and tod not in TIMES:
            raise ValueError(f"unknown time of day {tod!r}")
        self.override = tod

    @staticmethod
    def _key(label: str, tod: str) -> str:
        return f"{label}@{tod}"

    # ---- phrases ----
    def ready(self, label: str, tod: str | None = None) -> bool:
        """True once the phrase is final for this time of day: Claude has answered, or Claude is not available."""
        return self._key(label, tod or self.tod) in self.cache or self._client is None

    def get(self, label: str, tod: str | None = None) -> dict:
        """Phrase for a label at a time of day (default: the one in use): Claude's cached answer, else an older
        answer made without a time of day, else the built-in list. Starts Claude lookups for missing times of day."""
        tod = tod or self.tod
        with self._lock:
            hit = self.cache.get(self._key(label, tod))
            missing = [t for t in dict.fromkeys([tod, *TIMES]) if self._key(label, t) not in self.cache]
            if missing and label not in self._pending and self._client is not None:
                self._pending.add(label)
                threading.Thread(target=self._fetch, args=(label, missing), daemon=True).start()
            old = self.cache.get(label)
        return hit or old or _builtin(label)

    def _fetch(self, label: str, tods: list[str]) -> None:
        """The asked time of day first (so the object can be used at once), then the others side by side."""
        try:
            self._ask_claude(label, tods[0])
            rest = [threading.Thread(target=self._ask_claude, args=(label, t), daemon=True) for t in tods[1:]]
            for th in rest:
                th.start()
            for th in rest:
                th.join()
        finally:
            with self._lock:
                self._pending.discard(label)

    def _ask_claude(self, label: str, tod: str) -> None:
        a, client = self._anthropic, self._client
        if client is None:
            return
        try:
            r = client.beta.messages.create(
                model=MODEL,
                max_tokens=1024,
                output_config={"format": {"type": "json_schema", "schema": SCHEMA}, "effort": "low"},
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",    # if a safety check declines, the server retries on another model
                messages=[{"role": "user", "content": PROMPT.format(label=label, when=TIMES[tod][1])}],
            )
            if r.stop_reason != "end_turn":
                raise RuntimeError(f"stop_reason {r.stop_reason}")
            data = json.loads(next(b.text for b in r.content if b.type == "text"))
            word = "".join(c for c in data["word"].upper() if c.isascii() and c.isalpha())[:8] or _builtin(label)["word"]
            opts = []
            for o in data.get("options", [])[:3]:
                w = "".join(c for c in o["word"].upper() if c.isascii() and c.isalpha())[:8] or word
                opts.append({"word": w, "label_sv": o["label_sv"].strip(), "request_sv": o["request_sv"].strip()})
            entry = {"id": label, "word": word, "name_sv": data["name_sv"], "question_sv": data["question_sv"],
                     "request_sv": data["request_sv"], "menu_sv": data.get("menu_sv", ""), "options": opts,
                     "tod": tod, "source": "Claude"}
            with self._lock:
                self.cache[self._key(label, tod)] = entry
                CACHE.parent.mkdir(parents=True, exist_ok=True)
                CACHE.write_text(json.dumps(self.cache, ensure_ascii=False, indent=1))
            print(f"[phrases] {label} @ {tod} -> {entry['word']}: {', '.join(o['label_sv'] for o in opts)} (Claude)")
        except a.AuthenticationError:
            print("[phrases] Claude: no valid API key; using the built-in list")
            self._client = None
        except a.RateLimitError:
            print(f"[phrases] Claude rate limited for {label} @ {tod}; will retry next time")
        except a.APIStatusError as e:
            print(f"[phrases] Claude error {e.status_code} for {label} @ {tod}")
        except a.APIConnectionError:
            print(f"[phrases] no connection to Claude for {label} @ {tod}")
        except (KeyError, ValueError, StopIteration, RuntimeError) as e:
            print(f"[phrases] bad answer for {label} @ {tod}: {e}")


if __name__ == "__main__":
    import sys
    import time

    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
    p = Phrases()
    labels = sys.argv[1:] or ["cell phone", "cup", "remote"]
    for lab in labels:
        p.get(lab)
    while any(not p.ready(lab, t) for lab in labels for t in TIMES) and p._pending:
        time.sleep(1)
    for lab in labels:
        for t in TIMES:
            e = p.get(lab, t)
            print(f"{lab:12} {TIMES[t][0]:7} {e.get('menu_sv', '')}  ->  {' | '.join(o['label_sv'] for o in e.get('options', []))}")
