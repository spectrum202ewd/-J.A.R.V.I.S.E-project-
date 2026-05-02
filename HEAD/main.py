import EAR
import BRAIN
import MOUTH
import ACTIONS
import Wish
import sys
import os
import threading
import queue
import time
import pygame
from colorama import Fore, init
import INTERRUPT_LISTENER
import EMAIL

init(autoreset=True)

try:
    from Automation import OPEN
except ImportError:
    print("Warning: Automation package not found.")
    OPEN = None

# ── Command Queue ─────────────────────────────────────────────────────────────
# Mid-speech commands go here instead of being dropped.
# The main loop checks this first before listening for new input.
command_queue = queue.Queue()


# ── Speech ────────────────────────────────────────────────────────────────────

def speak_async(text: str) -> None:
    """
    Speaks text in a background thread.
    Starts the interrupt listener so the user can interrupt mid-speech.
    Any command heard during speech is saved to command_queue for execution.
    """
    if not text:
        return

    def _speak_and_cleanup():
        MOUTH.STOP_SPEECH = False
        INTERRUPT_LISTENER.start_interrupt_listener(command_queue)
        try:
            MOUTH.speak(text)
        finally:
            INTERRUPT_LISTENER.stop_interrupt_listener()

    threading.Thread(target=_speak_and_cleanup, daemon=True).start()


# ── Interruption ──────────────────────────────────────────────────────────────

def handle_interrupt(query: str) -> bool:
    """Returns True if this was a pure interrupt command with no action needed."""
    interrupt_only = ["shut up", "quiet", "silence", "enough"]
    if any(cmd in query for cmd in interrupt_only):
        if MOUTH.is_speaking:
            MOUTH.STOP_SPEECH = True
            if pygame.mixer.get_init():
                pygame.mixer.music.stop()
        print(Fore.RED + "[ INTERRUPTED ]")
        return True
    return False


# ── Command processor ─────────────────────────────────────────────────────────

def process_command(query: str) -> None:
    """
    Central command processor. Handles all commands the same way
    whether they came from the mic or the command_queue.
    """
    query = query.lower().strip()

    if not query or query == "none":
        return

    # Stop/interrupt
    if handle_interrupt(query):
        return

    # Termination
    if any(cmd in query for cmd in ["go to sleep", "exit", "shutdown jarvis"]):
        MOUTH.speak("Powering down all systems. Have a good one, Mr. Ashish.")
        sys.exit()

    # Battery
    elif "battery" in query:
        speak_async(ACTIONS.get_battery_status())

    # Lock
    elif "lock" in query and "system" in query:
        speak_async("Locking the workstation, Sir.")
        ACTIONS.lock_system()

    # Screenshot
    elif "screenshot" in query:
        speak_async(ACTIONS.take_screenshot())

    # Window management
    elif "close" in query and "window" in query:
        speak_async(ACTIONS.close_window())

    elif "switch" in query and "tab" in query:
        speak_async(ACTIONS.switch_tab())

    elif "minimize" in query:
        speak_async(ACTIONS.minimize_window())

    elif "maximize" in query:
        speak_async(ACTIONS.maximize_window())

    # Volume
    elif "volume" in query:
        if "up" in query:
            speak_async(ACTIONS.control_volume("up"))
        elif "down" in query:
            speak_async(ACTIONS.control_volume("down"))
        elif "mute" in query:
            speak_async(ACTIONS.control_volume("mute"))

    # Open
    elif "open" in query:
        if OPEN:
            target = query.replace("open", "").strip()
            try:
                response = OPEN.smart_open(target)
                speak_async(response)
            except Exception as e:
                speak_async(f"Sir, the automation snagged: {e}")
        else:
            speak_async("Sir, the Automation module is not properly linked.")

    # Capabilities
    elif any(k in query for k in ["what can you do", "your capabilities"]):
        speak_async(
            "Sir, I can manage your desktop, capture screenshots, "
            "control system audio, and I am your coding companion."
        )

    # Web search
    elif "search for" in query or "google search" in query:
        search_query = query.replace("google search", "").replace("search for", "").strip()
        speak_async(ACTIONS.search_google(search_query))

    # ── Email ─────────────────────────────────────────────────────────────────

    # Unread count
    elif "unread" in query and "email" in query:
        speak_async(EMAIL.get_unread_count())

    # Search emails by sender
    elif "email" in query and "from" in query:
        sender = query.split("from")[-1].strip()
        speak_async(EMAIL.search_emails(sender=sender))

    # Search emails by keyword
    elif ("search" in query or "find" in query) and "email" in query:
        keyword = query.replace("search", "").replace("find", "").replace("emails", "").replace("email", "").strip()
        speak_async(EMAIL.search_emails(keyword=keyword))

    # Mark as read
    elif "mark" in query and "read" in query:
        if "from" in query:
            sender = query.split("from")[-1].replace("as read", "").strip()
            speak_async(EMAIL.mark_as_read(sender=sender))
        else:
            keyword = query.replace("mark", "").replace("as read", "").replace("email", "").strip()
            speak_async(EMAIL.mark_as_read(keyword=keyword))

    # Delete emails
    elif "delete" in query and "email" in query:
        if "from" in query:
            sender = query.split("from")[-1].strip()
            speak_async(EMAIL.delete_email(sender=sender))
        else:
            keyword = query.replace("delete", "").replace("emails", "").replace("email", "").strip()
            speak_async(EMAIL.delete_email(keyword=keyword))

    # Send email — multi-turn voice flow
    elif "send email" in query or "compose email" in query:
        if "to" in query:
            recipient = query.split("to")[-1].strip()
        else:
            speak_async("Who should I send the email to, Sir?")
            recipient = EAR.listen().strip()

        speak_async("What should the subject be, Sir?")
        subject = EAR.listen().strip()

        speak_async("Go ahead with the message, Sir.")
        body = EAR.listen().strip()

        speak_async(f"Sending email to {recipient} with subject {subject}. Shall I proceed? Say yes or no.")
        confirm = EAR.listen()

        if "yes" in confirm.lower():
            speak_async(EMAIL.send_email(to=recipient, subject=subject, body=body))
        else:
            speak_async("Email cancelled, Sir.")

    # ── AI fallback — must always be last ─────────────────────────────────────
    else:
        chat_response = BRAIN.get_ai_response(query)
        speak_async(chat_response)


# ── Main loop ─────────────────────────────────────────────────────────────────

def start_jarvis():
    # Startup sequence
    try:
        startup_wish  = Wish.get_advanced_wish()
        system_report = Wish.get_system_report()
        MOUTH.speak(startup_wish)
        MOUTH.speak(system_report)
    except Exception as e:
        print(f"Startup error: {e}")
        MOUTH.speak("Systems initialized. I am online, Sir.")

    speak_async("Ready for your command.")

    while True:
        # ── Check queue first — mid-speech commands get priority ──────────────
        if not command_queue.empty():
            queued_command = command_queue.get()
            print(Fore.CYAN + f"[ QUEUED COMMAND ]: {queued_command}")
            process_command(queued_command)
            # Wait for INTERRUPT_LISTENER to release the mic before we listen again
            while MOUTH.is_speaking:
                time.sleep(0.1)
            time.sleep(0.3)  # Small buffer so mic is fully free
            continue

        # ── Normal listening ──────────────────────────────────────────────────
        query = EAR.listen()

        if not query or query.lower() == "none":
            continue

        process_command(query)


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    try:
        pygame.mixer.init()
        EAR._calibrate_microphone()
        start_jarvis()
    except KeyboardInterrupt:
        print("\nManual override: JARVIS stopped.")
        sys.exit()
    except Exception as e:
        print(f"Critical error: {e}")
