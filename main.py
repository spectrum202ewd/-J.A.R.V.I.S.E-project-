import EAR  # Your listening script
import BRAIN  # The brain we just made
import MOUTH  # Your William/Edge-TTS script


def start_jarvis():
    # Initial Greeting
    MOUTH.speak("Systems initialized. I am online and ready, Mr. Ashish.")

    while True:
        # 1. LISTEN
        query = EAR.take_command()  # Use whatever function name you gave your EAR

        if query == "none":
            continue

        # 2. THINK
        print(f"Ashish: {query}")
        response = BRAIN.reply_brain(query)

        # 3. SPEAK
        print(f"JARVIS: {response}")
        MOUTH.speak(response)


if __name__ == "__main__":
    start_jarvis()
