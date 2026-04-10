import React, { useEffect, useRef, useState } from 'react';
import './App.css';
import { generateMusicXml, uploadAudioFile } from './services/apiService';

const PROCESS_TEXTS = [
  'Analyzing harmonics...',
  'Detecting tempo...',
  'Writing notation...',
];

const JIANPU_MAP = {
  60: '1',
  61: '1#',
  62: '2',
  63: '2#',
  64: '3',
  65: '4',
  66: '4#',
  67: '5',
  68: '5#',
  69: '6',
  70: '6#',
  71: '7',
  72: '1',
  73: '1#',
  74: '2',
  75: '2#',
  76: '3',
  77: '4',
  78: '4#',
  79: '5',
  80: '5#',
  81: '6',
  82: '6#',
  83: '7',
  84: '1',
};

const DEMO_NOTES = [
  { note: 60, velocity: 64, time: 0.0, duration: 0.5 },
  { note: 64, velocity: 64, time: 0.5, duration: 0.5 },
  { note: 67, velocity: 64, time: 1.0, duration: 0.5 },
  { note: 69, velocity: 64, time: 1.5, duration: 0.5 },
  { note: 67, velocity: 64, time: 2.0, duration: 0.5 },
  { note: 64, velocity: 64, time: 2.5, duration: 0.5 },
  { note: 62, velocity: 64, time: 3.0, duration: 0.5 },
  { note: 60, velocity: 64, time: 3.5, duration: 0.5 },
  { note: 64, velocity: 64, time: 4.0, duration: 0.5 },
  { note: 67, velocity: 64, time: 4.5, duration: 0.5 },
];

function Icon({ name, size = 20, color = 'currentColor', strokeWidth = 2 }) {
  const commonProps = {
    width: size,
    height: size,
    viewBox: '0 0 24 24',
    fill: 'none',
    stroke: color,
    strokeWidth,
    strokeLinecap: 'round',
    strokeLinejoin: 'round',
    'aria-hidden': 'true',
  };

  switch (name) {
    case 'audio-lines':
      return (
        <svg {...commonProps}>
          <path d="M4 18v-6" />
          <path d="M8 20V4" />
          <path d="M12 16V8" />
          <path d="M16 21V3" />
          <path d="M20 14v-4" />
        </svg>
      );
    case 'music-4':
      return (
        <svg {...commonProps}>
          <path d="M9 18V5l10-2v13" />
          <circle cx="6" cy="18" r="3" />
          <circle cx="18" cy="16" r="3" />
        </svg>
      );
    case 'upload-cloud':
      return (
        <svg {...commonProps}>
          <path d="M12 16V8" />
          <path d="m8 12 4-4 4 4" />
          <path d="M20 16.5a4.5 4.5 0 0 0-1.2-8.8A6 6 0 0 0 7 9.5 4 4 0 0 0 8 17h12" />
        </svg>
      );
    case 'rewind':
      return (
        <svg {...commonProps}>
          <path d="m11 19-8-7 8-7v14Z" />
          <path d="m21 19-8-7 8-7v14Z" />
        </svg>
      );
    case 'play':
      return (
        <svg {...commonProps} fill={color} stroke="none">
          <path d="m8 5 11 7-11 7V5Z" />
        </svg>
      );
    case 'pause':
      return (
        <svg {...commonProps} fill={color} stroke="none">
          <rect x="7" y="5" width="4" height="14" rx="1" />
          <rect x="13" y="5" width="4" height="14" rx="1" />
        </svg>
      );
    case 'fast-forward':
      return (
        <svg {...commonProps}>
          <path d="m3 19 8-7-8-7v14Z" />
          <path d="m13 19 8-7-8-7v14Z" />
        </svg>
      );
    case 'zoom-out':
      return (
        <svg {...commonProps}>
          <circle cx="11" cy="11" r="7" />
          <path d="M21 21l-4.3-4.3" />
          <path d="M8 11h6" />
        </svg>
      );
    case 'zoom-in':
      return (
        <svg {...commonProps}>
          <circle cx="11" cy="11" r="7" />
          <path d="M21 21l-4.3-4.3" />
          <path d="M11 8v6" />
          <path d="M8 11h6" />
        </svg>
      );
    case 'download':
      return (
        <svg {...commonProps}>
          <path d="M12 3v12" />
          <path d="m7 10 5 5 5-5" />
          <path d="M5 21h14" />
        </svg>
      );
    case 'file-text':
      return (
        <svg {...commonProps}>
          <path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9Z" />
          <path d="M14 3v6h6" />
          <path d="M8 13h8" />
          <path d="M8 17h8" />
        </svg>
      );
    case 'code':
      return (
        <svg {...commonProps}>
          <path d="m8 16-4-4 4-4" />
          <path d="m16 8 4 4-4 4" />
          <path d="m14 4-4 16" />
        </svg>
      );
    case 'upload':
      return (
        <svg {...commonProps}>
          <path d="M12 21V9" />
          <path d="m7 14 5-5 5 5" />
          <path d="M5 3h14" />
        </svg>
      );
    default:
      return null;
  }
}

function getTrackNotes(result) {
  return result?.data?.midi?.tracks?.[0]?.notes?.length
    ? result.data.midi.tracks[0].notes
    : DEMO_NOTES;
}

function getNotationNotes(result) {
  return result?.data?.notation?.notes?.length ? result.data.notation.notes : [];
}

function splitNotesIntoRows(notes, rowSize = 6) {
  const rows = [];
  for (let index = 0; index < notes.length; index += rowSize) {
    rows.push(notes.slice(index, index + rowSize));
  }
  return rows.length ? rows : [DEMO_NOTES.slice(0, rowSize), DEMO_NOTES.slice(rowSize, rowSize * 2)];
}

function getNoteLeft(index, total) {
  if (total <= 1) {
    return 50;
  }
  return 10 + (75 * index) / (total - 1);
}

function getNoteTop(midiPitch) {
  const rawTop = 24 - (midiPitch - 65) * 4;
  return Math.max(-12, Math.min(48, rawTop));
}

function getJianpuText(result, notes) {
  const notationNotes = getNotationNotes(result);
  if (notationNotes.length) {
    return notationNotes.slice(0, 8).map((note) => note.jianpu || '?').join(' ');
  }
  return notes.slice(0, 8).map((note) => JIANPU_MAP[note.note] || '?').join(' ');
}

function formatDuration(seconds) {
  if (!seconds || Number.isNaN(seconds)) {
    return '0:00';
  }
  const rounded = Math.max(0, Math.round(seconds));
  const minutes = Math.floor(rounded / 60);
  const remainingSeconds = rounded % 60;
  return `${minutes}:${String(remainingSeconds).padStart(2, '0')}`;
}

function downloadTextFile(content, filename, type) {
  const blob = new Blob([content], { type });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

function App() {
  const [currentStep, setCurrentStep] = useState('upload');
  const [audioFile, setAudioFile] = useState(null);
  const [transcriptionResult, setTranscriptionResult] = useState(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [progress, setProgress] = useState(0);
  const [processText, setProcessText] = useState(PROCESS_TEXTS[0]);
  const [dragOver, setDragOver] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');
  const [audioUrl, setAudioUrl] = useState('');
  const [playbackProgress, setPlaybackProgress] = useState(0);
  const [currentPlaybackTime, setCurrentPlaybackTime] = useState(0);
  const [sheetZoom, setSheetZoom] = useState(1);

  const uploadInputRef = useRef(null);
  const audioRef = useRef(null);
  const processingTimerRef = useRef(null);
  const processingCompletedRef = useRef(false);
  const pendingResultRef = useRef(null);

  const displayedNotes = getTrackNotes(transcriptionResult);
  const noteRows = splitNotesIntoRows(displayedNotes);
  const audioDuration = audioRef.current?.duration || transcriptionResult?.data?.duration || 0;
  const jianpuText = getJianpuText(transcriptionResult, displayedNotes) || '1 2 3 4 5 6 7 1';

  useEffect(() => {
    if (!audioFile) {
      setAudioUrl('');
      return undefined;
    }

    const nextUrl = URL.createObjectURL(audioFile);
    setAudioUrl(nextUrl);

    return () => {
      URL.revokeObjectURL(nextUrl);
    };
  }, [audioFile]);

  useEffect(() => {
    return () => {
      if (processingTimerRef.current) {
        clearInterval(processingTimerRef.current);
      }
    };
  }, []);

  useEffect(() => {
    const audioElement = audioRef.current;
    if (!audioElement) {
      return undefined;
    }

    const handleTimeUpdate = () => {
      const duration = audioElement.duration || transcriptionResult?.data?.duration || 0;
      const nextTime = audioElement.currentTime || 0;
      setCurrentPlaybackTime(nextTime);
      setPlaybackProgress(duration ? (nextTime / duration) * 100 : 0);
    };

    const handleEnded = () => {
      setIsPlaying(false);
      setCurrentPlaybackTime(0);
      setPlaybackProgress(0);
    };

    audioElement.addEventListener('timeupdate', handleTimeUpdate);
    audioElement.addEventListener('ended', handleEnded);

    return () => {
      audioElement.removeEventListener('timeupdate', handleTimeUpdate);
      audioElement.removeEventListener('ended', handleEnded);
    };
  }, [audioUrl, transcriptionResult]);

  const updateProcessingText = (nextProgress) => {
    if (nextProgress > 70) {
      setProcessText(PROCESS_TEXTS[2]);
      return;
    }
    if (nextProgress > 30) {
      setProcessText(PROCESS_TEXTS[1]);
      return;
    }
    setProcessText(PROCESS_TEXTS[0]);
  };

  const startProcessingAnimation = () => {
    if (processingTimerRef.current) {
      clearInterval(processingTimerRef.current);
    }

    processingTimerRef.current = setInterval(() => {
      setProgress((previousProgress) => {
        const nextProgress = processingCompletedRef.current
          ? Math.min(previousProgress + 20, 100)
          : Math.min(previousProgress + Math.random() * 15, 92);

        updateProcessingText(nextProgress);

        if (nextProgress >= 100) {
          clearInterval(processingTimerRef.current);
          processingTimerRef.current = null;
          setTranscriptionResult(pendingResultRef.current);
          setTimeout(() => {
            setCurrentStep('result');
          }, 500);
        }

        return nextProgress;
      });
    }, 300);
  };

  const handleProcessingFailure = (message) => {
    if (processingTimerRef.current) {
      clearInterval(processingTimerRef.current);
      processingTimerRef.current = null;
    }

    processingCompletedRef.current = false;
    pendingResultRef.current = null;
    setCurrentStep('upload');
    setProgress(0);
    setProcessText(PROCESS_TEXTS[0]);
    setErrorMessage(message);
  };

  const handleFileUpload = async (file) => {
    if (!file) {
      return;
    }

    const lowerCaseName = file.name.toLowerCase();
    if (!lowerCaseName.endsWith('.mp3') && !lowerCaseName.endsWith('.wav')) {
      setErrorMessage('只支持 MP3/WAV 文件上传');
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setErrorMessage('文件大小不能超过 10MB');
      return;
    }

    setAudioFile(file);
    setErrorMessage('');
    setTranscriptionResult(null);
    setCurrentStep('processing');
    setProgress(0);
    setPlaybackProgress(0);
    setCurrentPlaybackTime(0);
    setIsPlaying(false);
    setSheetZoom(1);
    setProcessText(PROCESS_TEXTS[0]);
    processingCompletedRef.current = false;
    pendingResultRef.current = null;
    startProcessingAnimation();

    try {
      const result = await uploadAudioFile(file);
      pendingResultRef.current = result;
      processingCompletedRef.current = true;
    } catch (error) {
      handleProcessingFailure('音频处理失败，请确认后端服务已启动并重试。');
    }
  };

  const handleDrop = async (event) => {
    event.preventDefault();
    setDragOver(false);
    const file = event.dataTransfer.files?.[0];
    await handleFileUpload(file);
  };

  const handleNewUpload = () => {
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current.currentTime = 0;
    }
    if (processingTimerRef.current) {
      clearInterval(processingTimerRef.current);
      processingTimerRef.current = null;
    }

    setCurrentStep('upload');
    setAudioFile(null);
    setTranscriptionResult(null);
    setIsPlaying(false);
    setProgress(0);
    setProcessText(PROCESS_TEXTS[0]);
    setDragOver(false);
    setErrorMessage('');
    setPlaybackProgress(0);
    setCurrentPlaybackTime(0);
    setSheetZoom(1);
    processingCompletedRef.current = false;
    pendingResultRef.current = null;
  };

  const togglePlay = async () => {
    const audioElement = audioRef.current;
    if (!audioElement || !audioUrl) {
      return;
    }

    if (isPlaying) {
      audioElement.pause();
      setIsPlaying(false);
      return;
    }

    try {
      await audioElement.play();
      setIsPlaying(true);
    } catch (error) {
      setErrorMessage('当前音频无法播放，请重新上传后再试。');
    }
  };

  const handleSeek = (delta) => {
    const audioElement = audioRef.current;
    if (!audioElement) {
      return;
    }
    const duration = audioElement.duration || 0;
    const nextTime = Math.max(0, Math.min(audioElement.currentTime + delta, duration));
    audioElement.currentTime = nextTime;
    setCurrentPlaybackTime(nextTime);
    setPlaybackProgress(duration ? (nextTime / duration) * 100 : 0);
  };

  const activeNoteIndex = displayedNotes.findIndex((note) => {
    const start = note.time || 0;
    const end = start + (note.duration || 0.5);
    return currentPlaybackTime >= start && currentPlaybackTime <= end;
  });

  const downloadMusicXmlFile = async () => {
    if (!transcriptionResult?.data?.midi) {
      return;
    }

    try {
      const response = await generateMusicXml(transcriptionResult.data.midi);
      downloadTextFile(
        response.data.musicxml,
        `${audioFile?.name?.replace(/\.[^.]+$/, '') || 'notation'}.musicxml`,
        'application/vnd.recordare.musicxml+xml'
      );
    } catch (error) {
      setErrorMessage('MusicXML 生成失败，请稍后重试。');
    }
  };

  return (
    <div className="App">
      <audio ref={audioRef} src={audioUrl} preload="metadata" style={{ display: 'none' }} />

      <header>
        <div className="logo">
          <Icon name="audio-lines" size={22} />
          SonosAI
        </div>
        <nav>
          <a href="#how-it-works">How it works</a>
          <a href="#my-library">My Library</a>
        </nav>
      </header>

      <main>
        {currentStep === 'upload' && (
          <div id="upload-view" className="view-state active glass">
            <div
              className={`upload-zone ${dragOver ? 'dragover' : ''}`}
              onClick={() => uploadInputRef.current?.click()}
              onDragEnter={(event) => {
                event.preventDefault();
                setDragOver(true);
              }}
              onDragOver={(event) => {
                event.preventDefault();
                setDragOver(true);
              }}
              onDragLeave={(event) => {
                event.preventDefault();
                setDragOver(false);
              }}
              onDrop={handleDrop}
            >
              <div className="upload-icon-wrapper">
                <Icon name="music-4" size={32} color="currentColor" />
              </div>
              <h2 style={{ marginBottom: '12px', fontWeight: '600' }}>Upload Audio</h2>
              <button className="btn btn-primary" type="button">
                <Icon name="upload-cloud" size={18} color="white" />
                Select File
              </button>
              <p className="hint-text">Or drag &amp; drop your MP3/WAV here</p>
              <p className="hint-text" style={{ fontSize: '12px', marginTop: '8px' }}>
                Max duration: ≤60s • Auto-detects Piano &amp; Guitar
              </p>
              {errorMessage && (
                <p className="hint-text" style={{ color: '#c53030', marginTop: '20px' }}>
                  {errorMessage}
                </p>
              )}
              <input
                ref={uploadInputRef}
                type="file"
                accept=".mp3,.wav"
                style={{ display: 'none' }}
                onChange={(event) => {
                  void handleFileUpload(event.target.files?.[0]);
                  event.target.value = '';
                }}
              />
            </div>
          </div>
        )}

        {currentStep === 'processing' && (
          <div id="processing-view" className="view-state active glass">
            <div className="waveform-loader">
              <div className="bar"></div>
              <div className="bar"></div>
              <div className="bar"></div>
              <div className="bar"></div>
              <div className="bar"></div>
            </div>
            <h3>{processText}</h3>
            <p className="hint-text">AI is extracting notes</p>
            <div className="progress-container">
              <div className="progress-bar" style={{ width: `${progress}%` }}></div>
            </div>
          </div>
        )}

        {currentStep === 'result' && (
          <div id="result-view" className="view-state active">
            <div className="split-layout">
              <div className="glass player-panel">
                <div>
                  <h3 style={{ fontSize: '16px', color: 'var(--text-muted)' }}>Source Audio</h3>
                  <h2 style={{ fontSize: '20px', marginTop: '8px' }}>{audioFile?.name || 'melody_idea.mp3'}</h2>
                  <div className="fake-audio-wave">
                    <div className="playhead" id="playhead" style={{ left: `${playbackProgress}%` }}></div>
                  </div>
                  <p className="hint-text" style={{ marginTop: 0 }}>
                    {formatDuration(currentPlaybackTime)} / {formatDuration(audioDuration)}
                  </p>
                </div>

                <div className="controls">
                  <button className="icon-btn" type="button" onClick={() => handleSeek(-5)}>
                    <Icon name="rewind" size={20} />
                  </button>
                  <button
                    className="icon-btn"
                    type="button"
                    id="play-btn"
                    style={{ width: '64px', height: '64px', background: 'var(--primary)', color: 'white' }}
                    onClick={() => {
                      void togglePlay();
                    }}
                  >
                    <Icon name={isPlaying ? 'pause' : 'play'} size={24} color="white" />
                  </button>
                  <button className="icon-btn" type="button" onClick={() => handleSeek(5)}>
                    <Icon name="fast-forward" size={20} />
                  </button>
                </div>
              </div>

              <div className="glass sheet-panel" id="sheet-panel">
                <div className="sheet-toolbar">
                  <button className="tool-btn" type="button" onClick={() => setSheetZoom((value) => Math.max(0.8, value - 0.1))}>
                    <Icon name="zoom-out" size={16} />
                  </button>
                  <button className="tool-btn" type="button" onClick={() => setSheetZoom((value) => Math.min(1.4, value + 0.1))}>
                    <Icon name="zoom-in" size={16} />
                  </button>
                </div>

                <h3 style={{ fontSize: '16px', color: 'var(--text-muted)', marginBottom: '24px' }}>
                  Generated Notation
                </h3>

                <div className="staves" style={{ transform: `scale(${sheetZoom})`, transformOrigin: 'top center' }}>
                  {noteRows.map((row, rowIndex) => (
                    <div key={`row-${rowIndex}`} className="stave">
                      {row.map((note, noteIndex) => {
                        const overallIndex = rowIndex * 6 + noteIndex;
                        const isActive = activeNoteIndex === overallIndex;
                        return (
                          <div
                            key={`note-${rowIndex}-${noteIndex}`}
                            className={`note ${isActive ? 'active' : ''}`}
                            style={{
                              left: `${getNoteLeft(noteIndex, row.length)}%`,
                              top: `${getNoteTop(note.note)}px`,
                            }}
                          ></div>
                        );
                      })}
                    </div>
                  ))}
                </div>

                {transcriptionResult?.data?.notes_detected && (
                  <div className="jianpu-section" style={{ marginTop: '40px' }}>
                    <h4 style={{ fontSize: '14px', color: 'var(--text-muted)', marginBottom: '16px' }}>
                      Jianpu (Numbered Notation)
                    </h4>
                    <div className="jianpu-line" style={{ flexDirection: 'column', alignItems: 'flex-start' }}>
                      <span>{jianpuText}</span>
                      <span>| | | | | | | |</span>
                    </div>
                  </div>
                )}
              </div>
            </div>

            <div className="glass bottom-panel">
              <span style={{ fontWeight: '500' }}>Ready to play?</span>
              <div className="export-actions">
                <button className="btn btn-export" type="button" title="MIDI 导出后续接入">
                  <Icon name="download" size={16} color="#3182ce" /> MIDI
                </button>
                <button className="btn btn-export" type="button" title="PDF 导出后续接入">
                  <Icon name="file-text" size={16} color="#38a169" /> PDF
                </button>
                <button className="btn btn-export" type="button" onClick={() => void downloadMusicXmlFile()}>
                  <Icon name="code" size={16} color="#805ad5" /> MusicXML
                </button>
              </div>
              <button className="btn btn-secondary" type="button" style={{ marginLeft: '16px' }} onClick={handleNewUpload}>
                <Icon name="upload" size={16} /> Upload New
              </button>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
