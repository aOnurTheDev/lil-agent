import os
import queue
import subprocess

import numpy as np
import speech_recognition as sr
from faster_whisper import WhisperModel
from groq import Groq

client = Groq(api_key=os.environ["GROQ_API_KEY"])


def ai_komut_uret(metin: str) -> str:
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a Linux command generator. "
                    "Given a user's spoken request (which may have speech-to-text errors), "
                    "output ONLY the exact single-line bash command to execute it. "
                    "No explanations, no markdown, no code blocks, no backticks. "
                    "If the input is not a valid command request, output: NONE"
                ),
            },
            {"role": "user", "content": metin},
        ],
        temperature=0.0,
        max_tokens=200,
        reasoning_effort="low",
    )
    return (response.choices[0].message.content or "").strip()


TARAYICI = ["xdg-open", "https://github.com/sOn-Os/sOnOs"]
KAPAT = [
    "sh", "-c",
    r"""b=$(xdg-settings get default-web-browser | sed 's/\.desktop//'); [ -n "$b" ] && pkill -f "$b" """,
]
TERMINAL = [
    "sh", "-c",
    'for t in xdg-terminal-exec "$TERMINAL" cosmic-term kitty konsole kgx gnome-terminal alacritty foot xfce4-terminal xterm; do '
    'command -v "$t" >/dev/null && exec "$t"; done',
]


GRUPLAR = [
    (["files"], ["ls"]),
    (["create file", "create new file", "create new files", "create a file",
      "create a new file", "create a new files"], ["touch", "newfile.txt"]),
    (["delete file", "delete a file", "delete files", "delete a files"],
     ["rm", "newfile.txt"]),
    (["date", "eight", "mate", "bait", "hate", "bate", "8"], ["date"]),
    (["close browser", "close the browser", "close a browser",
      "close the a browser"], KAPAT),
    (["open browser", "open the browser", "open a browser"], TARAYICI),
    (["open steam"], ["steam"]),
    (["close steam"], ["pkill", "steam"]),
    (["open code", "open a code", "open the code"], ["code"]),
    (["close code", "close the code"], ["pkill", "-x", "code"]),
    (["ram", "memory"], ["free", "-h"]),
    (["disk", "disk usage", "disk space", "disc", "beast", "space"],
     ["df", "-h", "/"]),
    (["terminal", "open terminal", "open a terminal", "open the terminal",
      "open a new terminal"], TERMINAL),
    (["spotify", "open spotify", "open a spotify", "open the spotify"],
     ["spotify"]),
    (["close spotify", "close the spotify"], ["pkill", "spotify"]),
    (["clear"], ["clear"]),
]
KOMUTLAR = {ifade: komut for ifadeler, komut in GRUPLAR for ifade in ifadeler}


def calistir(metin: str):
    anahtar = metin.lower().strip(" .,!?")
    if not anahtar:
        return

    try:
        if anahtar in KOMUTLAR:
            subprocess.Popen(KOMUTLAR[anahtar])
            return

        komut = ai_komut_uret(metin)
        if not komut or komut.upper() == "NONE":
            print("Unknown command:", metin)
            return

        print("AI command:", komut)

        subprocess.Popen(["sh", "-c", komut])
    except Exception as hata:
        print("Hata:", hata)


def main():
    model = WhisperModel("large-v3-turbo", device="cuda", compute_type="int8_float16")
    q = queue.Queue()

    r = sr.Recognizer()
    mic = sr.Microphone(sample_rate=None)

    with mic as source:
        r.adjust_for_ambient_noise(source, duration=1)

    def on_audio(_, audio):
        q.put(audio)

    stop = r.listen_in_background(mic, on_audio, phrase_time_limit=8)
    print("Speak up... (press Ctrl+C to exit)", flush=True)

    try:
        while True:
            audio = q.get()
            raw = audio.get_raw_data(convert_rate=16000, convert_width=2)
            samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

            segments, _ = model.transcribe(
                samples,
                language="en",
                vad_filter=True,
                hotwords="open close create delete browser terminal files steam code spotify date memory disk clear",
            )
            for s in segments:
                metin = s.text.strip()
                print(metin, flush=True)
                calistir(metin)
    except KeyboardInterrupt:
        stop(wait_for_stop=False)
        print("\nExiting.")


if __name__ == "__main__":
    main()