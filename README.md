# OpenOdin

An open, local-first **AI assistant harness** for the desktop. Always listening,
but only *for its wake word* — when it hears **"hey jarvis"** it wakes up and acts.
The constant-listening layer is a tiny, purpose-built wake-word engine running
locally (no general model, no cloud, nothing recorded before the wake word).

> **v0.1** = the hard part done right: an ultra-light always-on listener + tray
> app + autostart that fires on **"hey jarvis"**. The pipeline it triggers
> (transcribe → reason → act → speak) lands in v0.2+.

## Architecture

```
ALWAYS-ON (local, ~2-5% of one core):
   mic (16kHz mono) -> ring buffer -> wake engine ──("hey jarvis")──┐
                                                                     ▼
TRIGGERED (lazy — none of this runs until woken):  on_wake() →  [v0.2: VAD → STT
                                  → route (local model | API) → skill → TTS]
```

Every layer is a swappable adapter — nothing locked to one vendor. Skills will be
added as **MCP servers** — the un-walled-garden answer to Alexa's gated skill store.

## Quick start (Windows 11)

```powershell
cd Desktop\Projects\OpenOdin
python -m venv .venv ; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

The default engine is **openWakeWord** with a pretrained **"hey jarvis"** — no
account, fully local, works instantly. Fetch the models once:

```powershell
python -c "import openwakeword.utils as u; u.download_models()"
```

Then run it:

```powershell
python -m openodin        # say "hey jarvis" → chirp + log line
```

A tray icon appears (pause / quit). To run hidden on every login:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\install_autostart.ps1
# remove later: scripts\uninstall_autostart.ps1
```

## Use your own wake word (optional)

Replace "hey jarvis" with a custom phrase like **"hey odin"** — one config line,
no code change (that's the adapter):

- **Porcupine** (instant, needs a free key): set `ODIN_WAKE_ENGINE=porcupine`, get
  a key at <https://console.picovoice.ai/> → `.env`, generate a **"Hey Odin"**
  keyword (Platform: Windows) → drop the `.ppn` in `assets\` → point
  `ODIN_PORCUPINE_KEYWORD` at it. Lower CPU, fewer false triggers.
- **openWakeWord** (fully open): train a custom model (synthetic speech via Piper +
  their Colab), then point `ODIN_OWW_MODEL` at the resulting `.onnx`.

## Privacy & security

- **Nothing is recorded or sent before the wake word.** The engine only watches
  for the keyword pattern and discards every frame.
- `.env` (your key) and `*.ppn` / model files are **gitignored** — never commit them.
- Tray **Pause** mutes the ear instantly.

## Roadmap

- **v0.1** ✅ always-on "hey jarvis" listener + tray + autostart
- **v0.2** VAD capture → local STT (faster-whisper) → print transcript
- **v0.3** route → one skill + Piper TTS reply (full voice round-trip)
- **v0.4** cloud-API skill + local-Ollama skill, then the **MCP skill layer**
