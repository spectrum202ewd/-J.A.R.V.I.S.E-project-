import speech_recognition as sr
from deep_translator import GoogleTranslator
from colorama import Fore, init
import MOUTH

init(autoreset=True)

# ── Configuration — tune these for your mic/room ──────────────────────────────
PHRASE_TIME_LIMIT         = 6     # Cut off after 6s max (was 10 — too long)
PAUSE_THRESHOLD           = 0.6   # Seconds of silence = end of phrase (was 1.0)
ENERGY_THRESHOLD          = 3500  # Normal mic sensitivity
SPEAKING_ENERGY_THRESHOLD = 7000  # When JARVIS is speaking (filters speaker bleed)
AMBIENT_DURATION          = 0.8   # Calibration time at startup

STOP_COMMANDS = [
    "stop", "shut up", "quiet", "silence", "enough",
    "go to sleep", "exit", "shutdown", "close program",
    "jarvis stop", "stop listening",
]

MISHEARD_NAMES = ["jar", "java", "jarv", "jahvis", "service", "jarvees"]

# ── One recognizer instance, reused forever ───────────────────────────────────
recognizer = sr.Recognizer()
recognizer.pause_threshold         = PAUSE_THRESHOLD
recognizer.dynamic_energy_threshold = False   # Manual control is faster
recognizer.energy_threshold        = ENERGY_THRESHOLD


# ── Startup calibration ───────────────────────────────────────────────────────

def _calibrate_microphone() -> None:
    print(Fore.LIGHTMAGENTA_EX + "Calibrating microphone...")
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=AMBIENT_DURATION)
    print(Fore.LIGHTMAGENTA_EX + f"Done. Threshold set to {recognizer.energy_threshold:.0f}")


# ── Text helpers ──────────────────────────────────────────────────────────────

def _needs_translation(text: str) -> bool:
    """Returns True only if the text contains non-ASCII (Hindi/Devanagari) chars."""
    return sum(1 for c in text if ord(c) >= 128) > 2


def _translate(text: str) -> str:
    """Translates to English — only called when Hindi is actually detected."""
    try:
        return GoogleTranslator(source="auto", target="en").translate(text).lower()
    except Exception:
        return text.lower()


def _fix_name(text: str) -> str:
    """Corrects common mishearings of 'jarvis'."""
    return " ".join(
        "jarvis" if w.strip(".,!?") in MISHEARD_NAMES else w
        for w in text.split()
    )


def _check_stop(text: str) -> str:
    """Returns 'exit' if a stop/shutdown command is detected."""
    if any(cmd in text for cmd in STOP_COMMANDS):
        print(Fore.RED + "\n[ Going to standby. ]")
        return "exit"
    return text


# ── Main listen function ──────────────────────────────────────────────────────

def listen() -> str:
    """
    Listens for a voice command and returns clean English text.

    Speed improvements over previous version:
    - pause_threshold reduced 1.0 → 0.6s  (cuts dead air faster)
    - phrase_time_limit reduced 10 → 6s   (stops waiting sooner)
    - Tries English recognition first      (skips translation API call)
    - Translation only runs if Hindi chars detected (saves ~300-500ms)
    - dynamic_energy_threshold disabled    (no recalibration overhead per call)
    """
    recognizer.energy_threshold = (
        SPEAKING_ENERGY_THRESHOLD if MOUTH.is_speaking else ENERGY_THRESHOLD
    )

    label = "[ INTERRUPT MODE ]" if MOUTH.is_speaking else "[ LISTENING... ]"
    print(Fore.LIGHTMAGENTA_EX + f"\n{label}")

    try:
        with sr.Microphone() as source:
            audio = recognizer.listen(
                source,
                timeout=None,
                phrase_time_limit=PHRASE_TIME_LIMIT,
            )

        print(Fore.LIGHTYELLOW_EX + "...")

        # ── Pass 1: English recognition (no network translation needed) ────────
        try:
            text = recognizer.recognize_google(audio, language="en-IN").lower().strip()
            if text and len(text) > 1:
                text = _fix_name(text)
                print(Fore.BLUE + f"Ashish: {text}")
                return _check_stop(text)
        except sr.UnknownValueError:
            pass  # English didn't match — fall through to Hindi

        # ── Pass 2: Hindi recognition + translation (fallback) ────────────────
        try:
            text = recognizer.recognize_google(audio, language="hi-IN").lower().strip()
            if text:
                if _needs_translation(text):
                    text = _translate(text)
                text = _fix_name(text)
                print(Fore.BLUE + f"Ashish: {text}")
                return _check_stop(text)
        except sr.UnknownValueError:
            return "none"

    except sr.RequestError as e:
        print(Fore.RED + f"API error (check internet): {e}")
        return "none"
    except Exception as e:
        print(Fore.RED + f"Error: {e}")
        return "none"

    return "none"


# ── Standalone test ───────────────────────────────────────────────────────────
if __name__ == "__main__":
    _calibrate_microphone()
    while True:
        result = listen()
        if result == "exit":
            print("Standby.")
            break
        if result != "none":
            print(f"Command: {result}")
