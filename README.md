# lil agent

A small voice-controlled Linux assistant. It transcribes microphone input locally with `faster-whisper`, runs built-in commands for common requests, and asks a Groq model for a Bash command when nothing matches.

> **Warning:** AI-generated commands are executed **immediately, without confirmation**. A misheard sentence or background noise could modify or delete your files. Use at your own risk.

## Features

- Local speech-to-text with `faster-whisper` (`large-v3-turbo`)
- NVIDIA GPU acceleration (CPU setup possible with a one-line change)
- Built-in voice commands for apps, files and system information
- AI fallback through Groq (`openai/gpt-oss-20b`)

## Requirements

- Linux with a working microphone
- Python 3 and PortAudio
- A Groq API key
- NVIDIA GPU for the default configuration

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate        # fish: source .venv/bin/activate.fish
pip install SpeechRecognition pyaudio faster-whisper numpy groq
```

For NVIDIA GPUs, also install the CUDA libraries:

```bash
pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"
```

Set your API key and library path.

bash / zsh:

```bash
export GROQ_API_KEY="your-api-key"
export LD_LIBRARY_PATH=$(echo "$PWD"/.venv/lib/python*/site-packages/nvidia/*/lib | tr ' ' ':')
```

fish:

```fish
set -x GROQ_API_KEY "your-api-key"
set -x LD_LIBRARY_PATH (string join : $PWD/.venv/lib/python*/site-packages/nvidia/*/lib)
```

## Usage

```bash
python main.py 2>/dev/null
```

Wait for `Speak up...`, then speak an English command. The model is downloaded on the first run. Press `Ctrl+C` to exit.

`2>/dev/null` hides noisy ALSA/JACK messages. Remove it while debugging.

## Voice commands

| Say | Action |
|---|---|
| "files" | List files (`ls`) |
| "create file" / "delete file" | Create / delete `newfile.txt` |
| "date" | Show date and time |
| "open browser" / "close browser" | Open the configured GitHub page / close the default browser |
| "open terminal" | Open a terminal |
| "open steam" / "close steam" | Start / stop Steam |
| "open code" / "close code" | Start / stop VS Code |
| "open spotify" / "close spotify" | Start / stop Spotify |
| "memory" / "ram" | Show memory usage |
| "disk" / "disk usage" | Show disk usage |
| "clear" | Clear the terminal |

A phrase must match exactly (case and surrounding punctuation are ignored).

## AI fallback

Any other phrase is sent as text to Groq. The model returns either a Bash command or `NONE`. A returned command is printed as `AI command: ...` and run with `sh -c`.

Audio stays on your machine, but the transcribed text of unmatched speech is sent to Groq. There is no wake word, so this includes anything the microphone picks up.

## No GPU

Change the model line in `main.py`:

```python
model = WhisperModel("small", device="cpu", compute_type="int8")
```

## Adding a command

Add an entry to `GRUPLAR` in `main.py`:

```python
(["open firefox"], ["firefox"]),
```

## Roadmap

- [ ] Confirmation before running AI commands
- [ ] Wake word
- [ ] Spoken replies