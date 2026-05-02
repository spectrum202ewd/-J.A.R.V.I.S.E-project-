import asyncio
import os
import edge_tts
import pygame
import time
import random

# JARVIS-like professional voice
VOICE = "en-AU-WilliamNeural"
STOP_SPEECH = False  # The new Kill Switch

# Global flag to let EAR.py know we are speaking
is_speaking = False

VOICE = "en-AU-WilliamNeural"


def play_audio(file_path):
    global is_speaking, STOP_SPEECH
    try:
        is_speaking = True
        if not pygame.mixer.get_init():
            pygame.mixer.init()

        pygame.mixer.music.load(file_path)
        pygame.mixer.music.play()

        # Monitor the "Stop" flag while playing
        while pygame.mixer.music.get_busy():
            if STOP_SPEECH:
                pygame.mixer.music.stop()
                break
            time.sleep(0.05)

        pygame.mixer.music.unload()
    finally:
        is_speaking = False
        STOP_SPEECH = False  # Reset for the next sentence


async def amain(TEXT, output_file) -> None:
    # If a stop was just requested, don't even start generating
    if STOP_SPEECH: return

    try:
        communicate = edge_tts.Communicate(TEXT, VOICE)
        await communicate.save(output_file)
        play_audio(output_file)
    except Exception as e:
        print(f"Edge-TTS Error: {e}")
    finally:
        time.sleep(0.1)
        if os.path.exists(output_file):
            try:
                os.remove(output_file)
            except:
                pass


def speak(TEXT):
    global STOP_SPEECH
    STOP_SPEECH = False # Ensure we are ready to talk
    unique_id = f"{int(time.time() * 1000)}_{random.randint(1, 1000)}"
    filename = f"speak_{unique_id}.mp3"
    output_file = os.path.join(os.getcwd(), "HEAD", filename)
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    asyncio.run(amain(TEXT, output_file))


if __name__ == "__main__":
    speak("System synchronized. Multithreading active.")