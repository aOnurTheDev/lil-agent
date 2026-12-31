import queue
import subprocess

import numpy as np
import speech_recognition as sr
from faster_whisper import WhisperModel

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


KOMUTLAR = {
    "files": ["ls"],
    "create file": ["touch", "newfile.txt"],
    "create new file": ["touch", "newfile.txt"],
    "create new files": ["touch", "newfile.txt"],
    "create a file": ["touch", "newfile.txt"],
    "create a new file": ["touch", "newfile.txt"],
    "create a new files": ["touch", "newfile.txt"],
    "delete file": ["rm", "newfile.txt"],
    "delete a file": ["rm", "newfile.txt"],
    "delete files": ["rm", "newfile.txt"],
    "delete a files": ["rm", "newfile.txt"],
    "date": ["date"],
    "eight": ["date"],
    "mate": ["date"],
    "bait": ["date"],
    "hate": ["date"],
    "bate": ["date"],
    "8": ["date"],
    "close browser": KAPAT,
    "close the browser": KAPAT,
    "close a browser": KAPAT,
    "close the a browser": KAPAT,
    "open the browser": TARAYICI,
    "open browser": TARAYICI,
    "open a browser": TARAYICI,
    "open steam": ["steam"],
    "close steam": ["pkill steam"],
    "open code": ["code"],
    "open a code": ["code"],
    "open the code": ["code"],
    "close the code": ["pkill","code"],
    "close code": [ "pkill","code"],
    "ram": ["free", "-h"],
    "memory": ["free", "-h"],
    "disk": ["df", "-h", "/"],
    "disk usage": ["df", "-h", "/"],
    "disk space": ["df", "-h", "/"],
    "disc": ["df", "-h", "/"],
    "beast": ["df", "-h", "/"],
    "space": ["df", "-h", "/"],
    "open terminal": TERMINAL,
    "open a terminal": TERMINAL,
    "open the terminal": TERMINAL,
    "open a new terminal": TERMINAL,
    "terminal": TERMINAL,
    "spotify": ["spotify"],
    "open spotify": ["spotify"],
    "open a spotify": ["spotify"],
    "open the spotify": ["spotify"],
    "close spotify": ["pkill", "spotify",
    "close the spotify": ["pkill", "spotify"],
    "clear": ["clear"],
}


def calistir(metin):
    temiz = "".join(c if c.isalnum() else " " for c in metin.lower())
    anahtar = " ".join(temiz.split())
    if anahtar in KOMUTLAR:
        subprocess.Popen(KOMUTLAR[anahtar])
    else:
        print("Unknown command:", metin)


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
            hotwords="open close create delete browser terminal file files date disk memory steam code",
        )
        for s in segments:
            print(s.text.strip(), flush=True)
            calistir(s.text.strip())
except KeyboardInterrupt:
    stop(wait_for_stop=False)
    print("\nExiting.")