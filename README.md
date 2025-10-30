Windows Use — Documentation

Overview

This repository provides a Windows desktop automation agent and a small GUI to interact with it. The agent (based on the `viora_computer_control` package in this repository) can use large language models (LLMs) to plan GUI actions and execute them via a tool registry. The GUI is a lightweight PyQt6 front end built to send natural language queries to the agent and display results.

This documentation covers: project layout, setup, how to run the CLI and GUI, how to enable simulated or real voice input, internal architecture, common troubleshooting tips, and next steps for development.

Project layout (key files)

- `gui.py` — GUI launcher that creates the LLM clients, agent, and launches the PyQt6 UI (`ui.launch_app`).
- `main.py` — CLI entrypoint. Offers a text/voice mode loop to send queries to the Agent.
- `ui/` — PyQt6 UI package.
  - `__init__.py` — Main ChatUI implementation (QWidget) and `launch_app` function. Contains the mic button, text input, send button, and a terminal-style output bar added below the main bar.
  - `thread.py` — Worker threads: `SpeechThread` and `AgentThread` (emit results back to UI).
  - `assets/` — (expected) icons used by the GUI (mic, send, icon.png). Ensure these exist in `ui/assets`.
- `viora_computer_control/` — Core agent package.
  - `agent/` — Agent implementation and tools registry.
  - `llms/` — LLM adapters (Google GenAI adapter and Groq adapter are present).
  - `messages/`, `telemetry/`, `tool/`, etc. — supporting modules for the agent.
- `requirements.txt` — Python dependencies needed for the project.

Quick start (Windows)

1. Create and activate a Python environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r .\requirements.txt
```

3. Environment variables

Create a `.env` file in the repo root (or set environment variables in Windows). The project uses:

- `GOOGLE_API_KEY` — required for the Google GenAI adapter (`viora_computer_control.llms.google`).
- `GROQ_API_KEY` — optional; used if you want to use Groq adapters for audio/whisper.

4. Run the CLI (interactive):

```powershell
python .\main.py
```

- When prompted, enter `text` or `voice` for input mode.
- In text mode: type queries and view agent responses.
- In voice mode: the repository does not include a production ASR backend by default. You can add a simple shim (see the "Speech shim" section) to simulate voice input in the console.

5. Run the GUI:

```powershell
python .\gui.py
```

- The GUI creates an `Agent` instance and launches a small window pinned near the top center of the primary screen.
- The input bar supports pressing Enter to send (Shift+Enter for newline).
- A terminal-like output bar appears below the main input after sending a query — it displays the agent output.
- The mic button is disabled by default unless you provide a `Speech` implementation and pass it into `gui.py`.

Speech shim (simulate voice quickly)

The repository ships without a working speech/ASR implementation by default. If you want a quick way to test the voice flow, create a simple `speech.py` in the project root (next to `main.py`/`gui.py`) with this minimal shim:

```python
# speech.py — minimal simulated speech shim
from types import SimpleNamespace

class Speech:
    def __init__(self, llm=None, verbose: bool=False):
        self.llm = llm
        self.verbose = verbose
        self.recording = False

    def start_recording(self):
        self.recording = True
        if self.verbose:
            print("[Speech] start_recording()")

    def stop_recording(self):
        self.recording = False
        if self.verbose:
            print("[Speech] stop_recording()")

    def invoke(self):
        # CLI: prompt for simulated speech
        try:
            text = input("Simulated speech input (type what you said, or 'exit'): ")
        except Exception:
            text = ""
        return SimpleNamespace(content=text)

    def process_audio(self):
        # GUI: try to show a QInputDialog if PyQt6 is running, otherwise return empty
        try:
            from PyQt6.QtWidgets import QInputDialog, QApplication
            app = QApplication.instance()
            if app:
                text, ok = QInputDialog.getText(None, "Simulated Speech Input", "Type simulated speech:")
                return SimpleNamespace(content=(text if ok else ""))
        except Exception:
            pass
        return SimpleNamespace(content="")
```

- To enable the mic in the GUI, edit `gui.py` and set `speech = Speech(llm=audio_llm, verbose=True)` (the current default `gui.py` intentionally sets `speech=None`).

Architecture notes

Agent flow
- The `Agent` (in `viora_computer_control.agent.service`) builds a prompt using the `Prompt` service and the desktop state, then calls the configured LLM adapter to get a response.
- The agent uses a `Registry` of tools (click, type, shell, etc.) located in `viora_computer_control.agent.tools.service` to execute desktop actions.
- The agent records telemetry and logs as it operates.

LLM adapters
- `viora_computer_control.llms.google.ChatGoogle` — adapter that wraps Google GenAI SDK (uses the `google.genai` package). It serializes messages and calls the model.
- `viora_computer_control.llms.groq.ChatGroq` — adapter for Groq with similar behavior, used for audio/whisper models when configured.

UI
- The UI lives inside `ui/__init__.py` and is a small PyQt6 widget designed for minimal screen real-estate.
- `ui/thread.py` contains QThread subclasses that run speech processing and agent invocation off the main thread and emit finished signals back to the UI.
- The UI now includes a terminal-like output bar (read-only `QTextEdit`) that appears under the input when a query is sent and shows the final agent output.

Files and responsibilities (concise)

- `gui.py` — app-level GUI launcher (creates LLM adapters and agent)
- `main.py` — CLI launcher with text/voice modes
- `ui/__init__.py` — ChatUI widget, send/mic handlers, output bar
- `ui/thread.py` — `SpeechThread` and `AgentThread` (emit strings back to UI)
- `viora_computer_control/` — core agent implementation (tools, llms, telemetry, etc.)
- `requirements.txt` — pip dependencies

Troubleshooting

- PyQt6 DPI warning on Windows:
  - You may see: "SetProcessDpiAwarenessContext() failed: Access is denied." — this is a Qt behavior on some Windows setups. It is usually a warning and does not prevent the GUI from running.

- LLM errors (quota / auth):
  - If the Google GenAI adapter returns 429 or credential errors, check that `GOOGLE_API_KEY` is set and the project has available quota and billing enabled.
  - For Groq, ensure `GROQ_API_KEY` is set.

- Mic disabled in GUI:
  - The GUI expects a `Speech` implementation to be passed into `launch_app`. The default `gui.py` currently uses `speech=None`. Add/enable a `speech.py` shim or a real ASR implementation and set `speech = Speech(...)` in `gui.py`.

Development notes

- Adding a real speech backend:
  - Use `sounddevice` or `pyaudio` to capture microphone audio and call an ASR model (local Whisper, OpenAI/whisper API, or Groq/another provider). Implement `start_recording()`, `stop_recording()`, and `process_audio()` (or `invoke()` for CLI) and return an object with a `.content` attribute.

- Streaming output to the UI:
  - The current `Agent` flow returns a final response. To stream logs to the UI in real time, you can:
    - Use a logging handler that appends to the UI's `output_bar` via signals.
    - Or change `AgentThread` to emit intermediate strings (requires the agent or LLM adapter to support streaming).

- Tests and CI: There are no unit tests in the repository currently. Add small unit tests for adapters and the `Agent` control flow if you plan to refactor.

Next steps / suggestions

- Provide a production `speech.py` that captures real audio and performs ASR.
- Add a toggle to the GUI to collapse/expand the terminal output bar and a button to clear the output.
- Provide a sample `.env.example` with variable names and placeholders for keys.
- Add basic unit tests for LLM adapter serialization and the prompt builder.

Contact & contribution

If you'd like, I can: create the simple `speech.py` shim in this repo, enable it by default in `gui.py`, or implement a real audio capture + Whisper flow. Tell me which direction you'd like and I will implement it next.
