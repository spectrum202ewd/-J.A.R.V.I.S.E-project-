"""
INTERRUPT_LISTENER.py

Runs while JARVIS is speaking.
If it hears a pure interrupt ("stop", "shut up") → kills audio immediately.
If it hears an actual command ("open youtube", "battery status") →
    kills audio AND puts the command in the queue for main.py to execute.
"""

import threading
import queue
import speech_recognition as sr
import pygame
import MOUTH
from colorama import Fore, init

init(autoreset=True)

# Pure interrupts — stop speech but don't queue anything
INTERRUPT_ONLY_PHRASES = [
    "stop", "shut up", "quiet", "silence", "enough",
    "ok thanks", "okay thanks", "got it",
]

_interrupt_recognizer = sr.Recognizer()
_interrupt_recognizer.energy_threshold          = 3500
_interrupt_recognizer.dynamic_energy_threshold  = True
_interrupt_recognizer.pause_threshold           = 0.5

_listener_thread: threading.Thread | None = None
_stop_flag = threading.Event()
_command_queue: queue.Queue | None = None


def _kill_audio() -> None:
    """Immediately stops JARVIS speaking."""
    MOUTH.STOP_SPEECH = True
    try:
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
    except Exception:
        pass


def _listen_for_interrupt() -> None:
    """
    Background thread. Listens in short 1s windows while JARVIS speaks.

    Two outcomes:
    1. Pure interrupt word → kill audio, exit (nothing queued)
    2. Real command        → kill audio + put command in queue for main loop
    """
    while not _stop_flag.is_set() and MOUTH.is_speaking:
        try:
            with sr.Microphone() as source:
                audio = _interrupt_recognizer.listen(
                    source, timeout=1, phrase_time_limit=5
                )

            text = _interrupt_recognizer.recognize_google(
                audio, language="en-IN"
            ).lower().strip()

            if not text:
                continue

            print(Fore.YELLOW + f"[ Mid-speech heard ]: {text}")

            # Pure interrupt — just stop, don't queue
            if any(phrase in text for phrase in INTERRUPT_ONLY_PHRASES):
                print(Fore.RED + "[ INTERRUPTED ]")
                _kill_audio()
                break

            # Real command — stop speaking AND queue the command
            print(Fore.CYAN + f"[ Command queued ]: {text}")
            _kill_audio()
            if _command_queue is not None:
                _command_queue.put(text)
            break

        except sr.WaitTimeoutError:
            continue       # No speech in this window — keep looping
        except sr.UnknownValueError:
            continue       # Couldn't make out words — keep looping
        except Exception:
            continue       # Any other error — don't crash the thread


def start_interrupt_listener(cmd_queue: queue.Queue) -> None:
    """
    Starts the background interrupt listener.
    cmd_queue: the shared Queue from main.py where commands will be deposited.
    """
    global _listener_thread, _stop_flag, _command_queue

    _command_queue = cmd_queue
    _stop_flag.clear()

    _listener_thread = threading.Thread(
        target=_listen_for_interrupt,
        daemon=True,
        name="InterruptListener",
    )
    _listener_thread.start()


def stop_interrupt_listener() -> None:
    """Signals the interrupt listener to stop after speech ends."""
    _stop_flag.set()
