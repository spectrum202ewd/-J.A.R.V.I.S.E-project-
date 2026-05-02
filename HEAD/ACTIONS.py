import os
import webbrowser
import subprocess
import pyautogui
import psutil
from datetime import datetime
from pathlib import Path

# ── Configuration ─────────────────────────────────────────────────────────────
# Screenshots go into a dedicated folder inside the project root
SCREENSHOT_DIR = Path(__file__).parent.parent / "Screenshots"


# ── Web ───────────────────────────────────────────────────────────────────────

def search_google(query: str) -> str:
    """Opens a Google search for the given query in the default browser."""
    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    webbrowser.open(url)
    return f"Searching Google for {query}. Results are on your screen, Sir."


# ── Screen ────────────────────────────────────────────────────────────────────

def take_screenshot() -> str:
    """
    Captures the screen and saves it with a timestamp so files never overwrite each other.
    Saves into a Screenshots/ folder in the project root.
    """
    try:
        SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)

        # Timestamp-based filename: JARVIS_2026-03-28_14-30-00.png
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename  = f"JARVIS_{timestamp}.png"
        path      = SCREENSHOT_DIR / filename

        pyautogui.screenshot(str(path))
        return f"Screenshot saved as {filename}, Sir."
    except Exception as e:
        return f"Sir, I encountered an error while saving the screenshot: {e}"


# ── Volume & Media ────────────────────────────────────────────────────────────

def control_volume(action: str) -> str:
    """Controls system volume. Action should contain 'up', 'down', or 'mute'."""
    if "up" in action:
        pyautogui.press("volumeup")
        return "Increasing volume, Sir."
    elif "down" in action:
        pyautogui.press("volumedown")
        return "Decreasing volume, Sir."
    elif "mute" in action:
        pyautogui.press("volumemute")
        return "Systems muted, Sir."
    return "I didn't catch that volume command, Sir."


def media_control(state: str) -> str:
    """Toggles play/pause for any active media."""
    pyautogui.press("playpause")
    return f"Media {state}, Sir."


# ── Window Management ─────────────────────────────────────────────────────────

def close_window() -> str:
    """Closes the currently active window."""
    pyautogui.hotkey("alt", "f4")
    return "Closing the active application, Sir."


def switch_tab() -> str:
    """Switches to the next browser or application tab."""
    pyautogui.hotkey("ctrl", "tab")
    return "Switching tabs for you, Sir."


def minimize_window() -> str:
    """Minimizes the currently active window."""
    pyautogui.hotkey("win", "down")
    return "Minimizing the window, Sir."


def maximize_window() -> str:
    """Maximizes the currently active window."""
    pyautogui.hotkey("win", "up")
    return "Maximizing the window, Sir."


# ── System ────────────────────────────────────────────────────────────────────

def get_battery_status() -> str:
    """Returns the current battery percentage and charging state."""
    battery = psutil.sensors_battery()

    if battery is None:
        return "Sir, this system doesn't appear to have a battery — or the sensor is unavailable."

    status  = "and charging" if battery.power_plugged else "and on battery power"
    percent = round(battery.percent)

    if percent <= 15 and not battery.power_plugged:
        warning = " I'd recommend plugging in soon, Sir."
    else:
        warning = ""

    return f"The system is at {percent} percent {status}.{warning}"


def lock_system() -> str:
    """Locks the Windows workstation immediately."""
    os.system("rundll32.exe user32.dll,LockWorkStation")
    return "Securing the workstation now, Sir."


def shutdown_system() -> str:
    """Shuts down the computer after a 10-second delay."""
    subprocess.Popen("shutdown /s /t 10", shell=True)
    return "Initiating shutdown in 10 seconds, Sir. I hope it was a productive session."


def restart_system() -> str:
    """Restarts the computer after a 10-second delay."""
    subprocess.Popen("shutdown /r /t 10", shell=True)
    return "Restarting the system in 10 seconds, Sir."


def cancel_shutdown() -> str:
    """Cancels a pending shutdown or restart."""
    subprocess.Popen("shutdown /a", shell=True)
    return "Shutdown cancelled, Sir. Continuing as you were."
