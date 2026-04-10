# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**AI音乐图谱生成 (AI Music to Graph Generation)** - An application that converts audio files into sheet music (五线谱, guitar tabs, 简谱, etc.).

**Target Users**: Music beginners who want to record their melodies, and intermediate users who need sheet music generation.

## Technical Architecture

```
Audio Upload → Backend (Basic Pitch) → MIDI → MusicXML → Frontend (VexFlow) → Sheet Music
```

**Processing Pipeline**:
1. Audio file upload (.mp3/.wav)
2. Audio → CQT → Basic Pitch model → Note sequence → MIDI
3. MIDI → MusicXML conversion
4. Frontend renders sheet music using VexFlow

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | React + VexFlow |
| Backend | Python (FastAPI) |
| Audio Processing | librosa |
| Core AI Model | Basic Pitch (Spotify open-source) |
| Data Formats | MIDI, MusicXML |

## Development Commands

### Frontend (React)
```bash
# Start development server
npm start

# Build for production
npm run build

# Run tests
npm test
```

### Backend (FastAPI)
```bash
# Set up virtual environment
cd backend
python -m venv venv
venv\Scripts\activate    # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Run development server (choose one method)
uvicorn app.main:app --reload --port 8000
# OR
python run.py
# OR use Windows script:
# start.bat

# Run tests
pytest tests/ -v
```

## Code Architecture

### Backend Structure
```
backend/
├── app/
│   ├── main.py           # FastAPI application entry point
│   ├── api/
│   │   └── upload.py     # File upload API endpoint
│   ├── services/
│   │   ├── audio_processor.py  # Audio processing logic
│   │   ├── midi_converter.py   # MIDI conversion
│   │   └── musicxml_converter.py # MusicXML conversion
│   └── utils/
│       ├── logger.py      # Logging utilities
│       └── log_viewer.py # Log viewing API
├── tests/               # Test suite
│   ├── conftest.py      # pytest configuration
│   ├── test_api.py      # API endpoint tests
│   ├── test_audio_processor.py  # Audio processing tests
│   ├── test_midi_converter.py   # MIDI conversion tests
│   └── test_musicxml_converter.py # MusicXML conversion tests
├── requirements.txt     # Python dependencies
├── run.py              # Alternative runner script
├── start.bat           # Windows startup script
└── start.sh            # Linux/Mac startup script
```

### Frontend Structure
```
frontend/
├── src/
│   ├── components/       # React components
│   │   ├── UploadSection.js
│   │   ├── ProcessingSection.js
│   │   ├── ResultSection.js
│   │   ├── AudioPlayer.js
│   │   └── SheetMusic.js  # VexFlow sheet music rendering
│   ├── App.js            # Main application component
│   └── index.js         # React entry point
├── package.json         # Dependencies and scripts
└── public/              # Static assets
```

## Key Dependencies

- **Basic Pitch**: Spotify's open-source model for audio-to-MIDI transcription
- **VexFlow**: JavaScript library for rendering music notation
- **librosa**: Python library for audio analysis
- **music21**: Python library for MIDI and MusicXML handling

## MVP Scope (Phase 1)

- Single voice pitch recognition and staff notation output (piano/single instrument)
- Basic rhythm detection with MIDI/简谱 export
- Simple editing interface: note adjustment, error feedback
- Web application with file upload and playback preview
- Acceptance criteria: transcription accuracy ≥80%, response time <30 seconds

## Future Roadmap

- **v1**: Multi-voice recognition, vocal separation, real-time microphone input, video link import
- **v2**: Multi-instrument support (guitar, drums), guitar tablature output, mobile app, collaboration features

## Important Notes

1. **Basic Pitch Model**: The model is large (~100MB) and should be cached locally to avoid repeated downloads
2. **Audio Limits**: Current implementation limits uploads to 10MB and supports MP3/WAV formats
3. **CORS Configuration**: Backend is configured for localhost:5173 and localhost:3000 (React dev servers)
4. **Error Handling**: Both frontend and backend have comprehensive error handling for invalid audio formats
5. **Testing**: Use pytest for backend tests and npm test for frontend tests
6. **Logging**: Backend includes comprehensive logging with a log viewer API endpoint (/logs)
7. **Startup Scripts**: Windows users can use `start.bat` for easy backend setup and startup
8. **Running Tests**: Run `pytest tests/ -v` from the backend directory with the virtual environment activated