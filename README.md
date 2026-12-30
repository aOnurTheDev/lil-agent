# lil agent

A tiny voice-controlled assistant for Linux. It listens to your microphone, transcribes speech locally with Whisper, and runs matching commands. No cloud speech API needed.

## Features

- Local speech recognition with `faster-whisper` (`large-v3-turbo`)
- GPU acceleration on NVIDIA cards
- Opens and closes your browser, opens your terminal and apps
- Shows date, memory and disk usage
- Easy to extend with your own commands

## Requirements

- Linux with a working microphone
- Python 3
- PortAudio (for PyAudio)
- NVIDIA GPU with up-to-date drivers (tested target: RTX 4050)

## Installation

From the project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate        # fish: source .venv/bin/activate.fish
pip install SpeechRecognition pyaudio faster-whisper numpy
pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"
```

Point the loader to the CUDA libraries.

bash / zsh:

```bash
export LD_LIBRARY_PATH=$(echo "$PWD"/.venv/lib/python*/site-packages/nvidia/*/lib | tr ' ' ':')
```

fish:

```fish
set -x LD_LIBRARY_PATH (string join : $PWD/.venv/lib/python*/site-packages/nvidia/*/lib)
```

## Usage

```bash
python main.py 2>/dev/null
```

Wait for `Speak up...`, then say a command. The model is downloaded on the first run. Press `Ctrl+C` to exit.

`2>/dev/null` hides noisy ALSA/JACK messages. Remove it when debugging.

## Voice commands

| Say | Action |
|---|---|
| "open browser" / "close browser" | Open the project page / close the default browser |
| "open terminal" | Open a terminal |
| "open code" | Open VS Code |
| "open steam" | Open Steam |
| "open spotify" | Open Spotify |
| "create file" / "delete file" | Create / delete `newfile.txt` |
| "files" | List files in the current folder |
| "date" | Show date and time |
| "memory" | Show RAM usage |
| "disk" | Show disk usage |

## Adding a command

Add a line to `KOMUTLAR` in `main.py`:

```python
"open firefox": ["firefox"],
```

## No GPU?

Change the model line in `main.py`:

```python
model = WhisperModel("small", device="cpu", compute_type="int8")
```

## Warning

There is no wake word yet: any recognized phrase that matches a command runs immediately. Closing the browser can lose unsaved work.

## Roadmap

- [ ] Wake word
- [ ] Flexible command matching
- [ ] Spoken replies (TTS)
- [ ] LLM integration