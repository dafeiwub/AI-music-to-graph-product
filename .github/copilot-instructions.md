---
name: AI Music to Graph Product
description: "Workspace instructions for AI音乐图谱生成 - converts audio files to musical scores using AI. Uses React + FastAPI + Basic Pitch. MVP focus: single-voice pitch recognition with ≥80% accuracy."
---

# AI Music to Graph Product - Workspace Instructions

## Project Vision

**Goal:** Enable users to upload audio files and automatically convert them to musical notation (sheet music—五线谱、吉他六线谱 etc.)

**Target Users:**
- Music beginners (记录旋律) - transcribe humming/singing to notes
- Intermediate players (生成乐谱) - extract sheet music from any audio

**Acceptance Criteria (MVP Phase):**
- Single-voice pitch recognition accuracy ≥80%
- Response time <30 seconds
- Support MIDI/simplified notation export
- Web platform with file upload and playback verification

See [introduction.md](../introduction.md) for detailed roadmap (3 phases) and use cases.

## Architecture Overview

### System Flow
```
Audio Upload (.mp3/.wav) 
  → Backend Audio Processing (Basic Pitch model + librosa)
  → MIDI Generation
  → MusicXML Conversion
  → Frontend Sheet Music Rendering (VexFlow)
  → User Downloads (MIDI/PDF)
```

### Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Frontend** | React + VexFlow | UI, sheet music rendering, interactions |
| **Backend** | Python + FastAPI | REST API, audio processing, ML inference |
| **Audio-to-MIDI** | Basic Pitch (Spotify) + librosa | Core ML: pitch detection & CQT analysis |
| **Data Formats** | MIDI, MusicXML | Cross-platform compatibility |

### Directory Structure (Planned)
```
.
├── frontend/                 # React app
│   ├── src/
│   ├── package.json
│   └── .vexflowrc (VexFlow config)
├── backend/                  # FastAPI + Basic Pitch
│   ├── app/
│   ├── requirements.txt
│   └── config.py
├── docs/                     # Shared documentation
├── .github/                  # Workflows, CI/CD
└── introduction.md           # Project brief
```

## Development Conventions

### Backend (Python/FastAPI)

**Setup:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
```

**Running:**
```bash
uvicorn app.main:app --reload --port 8000
```

**Key Modules (to create):**
- `app/audio_processor.py` - librosa + Basic Pitch integration
- `app/midi_generator.py` - MIDI sequence construction
- `app/routes/upload.py` - File upload endpoint
- `app/models/` - Pydantic schemas for requests/responses

**Testing:**
```bash
pytest tests/backend/ -v
```

---

### Frontend (React + VexFlow)

**Setup:**
```bash
cd frontend
npm install
```

**Running (dev mode):**
```bash
npm start
```

**Building:**
```bash
npm run build
```

**Key Components (to create):**
- `src/components/AudioUpload` - File input with drag-drop
- `src/components/SheetViewer` - VexFlow score display with zoom/scroll
- `src/components/PlaybackControls` - Play/pause verification
- `src/api/client.ts` - FastAPI integration

**Testing:**
```bash
npm test
```

---

## Required Dependencies (When Creating Files)

### Backend Requirements
```
fastapi==0.104.1
uvicorn==0.24.0
librosa==0.10.0
basic_pitch==0.3.1  # Spotify's model
mido==1.3.0  # MIDI handling
pydantic==2.0.0
python-multipart==0.0.6
```

### Frontend Dependencies
```json
{
  "react": "^18.2.0",
  "vexflow": "^4.1.0",
  "axios": "^1.6.0"
}
```

---

## MVP Scope (Phase 1)

### Features to Implement
1. ✅ Audio file upload (.mp3, .wav)
2. ✅ Pitch detection → MIDI conversion (Basic Pitch model)
3. ✅ MusicXML rendering (VexFlow)
4. ✅ Basic sheet editing (adjust notes, tweak timing)
5. ✅ Download MIDI / PDF
6. ✅ Playback verification before export

### Non-Features (Out of Scope for v0)
- ❌ Multi-voice/harmony detection (→ v1)
- ❌ Drum/percussion recognition (→ v2)
- ❌ Real-time mic input (→ v1)
- ❌ Video import (→ v1)
- ❌ Multi-language UI (→ v1+)

---

## Testing & Validation

### Acceptance Criteria Checklist
```
□ Pitch accuracy ≥80% (validate on known samples)
□ Processing time <30s for typical 3-minute track
□ MIDI export verified playable in DAW
□ Sheet music renders correctly across browsers
□ Error handling for invalid audio formats
```

### Test Coverage Target
- Backend: Unit tests for audio processing pipeline (target: 80%+)
- Frontend: Component tests for sheet viewer
- Integration: End-to-end upload→download workflow

---

## Common Workflows

### Adding a New Model/Format Support
1. Update `backend/app/audio_processor.py` with new processor
2. Add Pydantic schema in `backend/app/models/`
3. Add endpoint in `backend/app/routes/`
4. Update frontend UI with new input option

### Debugging Audio Processing
```bash
# Backend: Inspect intermediate outputs
python -c "from app.audio_processor import debug_pitch_detection; debug_pitch_detection('test.wav')"

# Frontend: Enable VexFlow debug logs in DevTools
localStorage.setItem('DEBUG', 'vexflow:*')
```

### Deployment Checklist
- [ ] Env variables configured (.env files)
- [ ] CORS settings secured (frontend URL whitelisted)
- [ ] Model download + caching verified
- [ ] Upload file size limits enforced
- [ ] Rate limiting in place
- [ ] Error logging configured

---

## Links & References

- **Basic Pitch Docs:** https://github.com/spotify/basic-pitch
- **VexFlow Guide:** https://github.com/0xfe/vexflow
- **FastAPI Docs:** https://fastapi.tiangolo.com/
- **React Best Practices:** https://react.dev/
- **MIDI Format:** https://www.midi.org/

---

## Project Phases (Reference)

**v0/MVP (now):** Single-voice pitch recognition + five-line staff → MIDI/PDF download

**v1 (next):** Multi-voice, real-time input, chord detection, YouTube import

**v2 (future):** Multi-instrument, alternative notations (guitar tabs, number notation), mobile app, plugin integrations

---

## Maintenance Notes

- **Model Caching:** Basic Pitch model is large (~100MB). Implement local caching to avoid re-downloads.
- **Audio Limits:** Set upload limit to 200MB to prevent memory issues during processing.
- **Browser Compatibility:** Test VexFlow rendering on Chrome, Firefox, Safari (desktop recommended for v0).
- **Performance:** Monitor pitch detection latency; consider GPU acceleration if CPU bottleneck emerges.
