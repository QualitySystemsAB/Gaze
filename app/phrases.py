"""Object label (from YOLO) -> what the person probably wants, in Swedish, via Claude.

Each new label is sent to Claude once, in the background, as soon as YOLO first sees it, and cached in
data/phrases.json, so asking is instant. Until Claude answers (or without a key) a built-in list is used.
Only the label text goes to Claude: never an image of the person.
"""

from __future__ import annotations

import json
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "phrases.json"
MODEL = "claude-opus-5-5"       # better patient-minded choices than Haiku; about 1 cent per new object, cached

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
Vad vill personen troligen? Tänk på det vanligaste behovet (en kopp betyder ofta att hen är törstig och vill ha vatten).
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
        try:
            import anthropic

            self._client = anthropic.Anthropic()
            self._anthropic = anthropic
        except Exception as e:
            print(f"[phrases] no Claude client ({e}); using the built-in list")

    def ready(self, label: str) -> bool:
        """True once the phrase is final: Claude has answered, or Claude is not available."""
        return (label in self.cache and "options" in self.cache[label]) or self._client is None

    def get(self, label: str) -> dict:
        """Phrase for a label right now (cached Claude answer, else built-in); starts a Claude lookup if new."""
        with self._lock:
            hit = self.cache.get(label)
            stale = hit is not None and "options" not in hit      # cached before the choice menu existed
            if (hit is None or stale) and label not in self._pending and self._client is not None:
                self._pending.add(label)
                threading.Thread(target=self._ask_claude, args=(label,), daemon=True).start()
        return hit or _builtin(label)

    def _ask_claude(self, label: str) -> None:
        a = self._anthropic
        try:
            r = self._client.beta.messages.create(
                model=MODEL,
                max_tokens=1024,
                output_config={"format": {"type": "json_schema", "schema": SCHEMA}, "effort": "low"},
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",    # if a safety check declines, the server retries on another model
                messages=[{"role": "user", "content": PROMPT.format(label=label)}],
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
                     "source": "Claude"}
            with self._lock:
                self.cache[label] = entry
                CACHE.parent.mkdir(parents=True, exist_ok=True)
                CACHE.write_text(json.dumps(self.cache, ensure_ascii=False, indent=1))
            print(f"[phrases] {label} -> {entry['word']}: {entry['question_sv']} (Claude)")
        except a.AuthenticationError:
            print("[phrases] Claude: no valid API key; using the built-in list")
            self._client = None
        except a.RateLimitError:
            print(f"[phrases] Claude rate limited for {label}; will retry next time")
        except a.APIStatusError as e:
            print(f"[phrases] Claude error {e.status_code} for {label}")
        except a.APIConnectionError:
            print(f"[phrases] no connection to Claude for {label}")
        except (KeyError, ValueError, StopIteration, RuntimeError) as e:
            print(f"[phrases] bad answer for {label}: {e}")
        finally:
            with self._lock:
                self._pending.discard(label)


if __name__ == "__main__":
    import time

    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
    p = Phrases()
    for lab in ["cup", "remote", "potted plant"]:
        p.get(lab)
    time.sleep(8)
    for lab in ["cup", "remote", "potted plant"]:
        print(lab, p.get(lab))
