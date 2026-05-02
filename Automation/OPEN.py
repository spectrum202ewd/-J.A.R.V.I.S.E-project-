import os
import webbrowser
import subprocess
import pyautogui as ui
import time

# Prevent pyautogui from moving too fast
ui.PAUSE = 0.3
ui.FAILSAFE = True   # Move mouse to top-left corner to abort if something goes wrong

# ── Known websites ────────────────────────────────────────────────────────────
SITES: dict[str, str] = {
    "youtube":       "https://www.youtube.com",
    "google":        "https://www.google.com",
    "github":        "https://www.github.com",
    "chatgpt":       "https://chat.openai.com",
    "stack overflow":"https://stackoverflow.com",
    "instagram":     "https://www.instagram.com",
    "whatsapp":      "https://web.whatsapp.com",
    "gmail":         "https://mail.google.com",
    "linkedin":      "https://www.linkedin.com",
    "facebook":      "https://www.facebook.com",
    "amazon":        "https://www.amazon.in",
    "netflix":       "https://www.netflix.com",
    "spotify":       "https://open.spotify.com",
    "canva":         "https://www.canva.com",
    "reddit":        "https://www.reddit.com",
    "twitter":       "https://www.twitter.com",
    "x":             "https://www.x.com",
}

# ── Known desktop applications ────────────────────────────────────────────────
# These use subprocess so they don't block and open faster than Windows Search
APPS: dict[str, str] = {
    "notepad":     "notepad.exe",
    "calculator":  "calc.exe",
    "paint":       "mspaint.exe",
    "wordpad":     "write.exe",
    "task manager":"taskmgr.exe",
    "file explorer":"explorer.exe",
    "cmd":         "cmd.exe",
    "terminal":    "cmd.exe",
    "control panel":"control.exe",
    "settings":    "ms-settings:",          # Windows 10/11 Settings
    "chrome":      r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "vs code":     r"C:\Users\%USERNAME%\AppData\Local\Programs\Microsoft VS Code\Code.exe",
}


# ── Helpers ───────────────────────────────────────────────────────────────────

def _open_site(url: str, name: str) -> str:
    """Opens a URL in the default browser."""
    webbrowser.open(url)
    return f"Accessing {name} for you, Sir."


def _open_app(command: str, name: str) -> str:
    """Launches a known application directly without using Windows Search."""
    try:
        # Expand %USERNAME% and similar env vars in the path
        command = os.path.expandvars(command)

        if command.startswith("ms-"):
            # Windows URI scheme (e.g. ms-settings:)
            os.startfile(command)
        else:
            subprocess.Popen(command, shell=True)

        return f"Launching {name} for you, Sir."
    except Exception as e:
        return f"Sir, I found {name} but couldn't launch it. Error: {e}"


def _windows_search_fallback(target: str) -> str:
    """
    Last resort: opens Windows Search, types the target, and presses Enter.
    Used for apps or files not in the known list above.
    """
    try:
        ui.press("win")
        time.sleep(0.8)           # Wait for Start Menu animation
        ui.write(target, interval=0.08)
        time.sleep(0.6)           # Wait for search results to populate
        ui.press("enter")
        return f"Searched Windows for '{target}' and launched the top result, Sir."
    except Exception as e:
        return f"Sir, the Windows Search fallback failed. Error: {e}"


# ── Main entry point ──────────────────────────────────────────────────────────

def smart_open(target: str) -> str:
    """
    Intelligently opens websites, known apps, or falls back to Windows Search.

    Priority order:
        1. Known website  → opens directly in browser (fastest)
        2. Known app      → launches via subprocess (fast, no Search delay)
        3. Looks like URL → opens in browser with https://
        4. Unknown        → Windows Search fallback (slowest but most flexible)

    Args:
        target: The cleaned command string, e.g. "youtube", "notepad", "spotify"

    Returns:
        A spoken response string for MOUTH.speak()
    """
    target = target.lower().strip()

    # 1. Direct website match
    if target in SITES:
        return _open_site(SITES[target], target)

    # 2. Direct app match
    if target in APPS:
        return _open_app(APPS[target], target)

    # 3. Looks like a URL the user said directly (e.g. "amazon.com", "github.com")
    if "." in target and " " not in target:
        url = f"https://{target}" if not target.startswith("http") else target
        return _open_site(url, target)

    # 4. Partial match — e.g. user said "open the calculator" and target is "the calculator"
    for app_name in APPS:
        if app_name in target:
            return _open_app(APPS[app_name], app_name)

    for site_name in SITES:
        if site_name in target:
            return _open_site(SITES[site_name], site_name)

    # 5. Nothing matched — use Windows Search as a last resort
    return _windows_search_fallback(target)
