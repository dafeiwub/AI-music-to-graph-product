"""
音频处理服务
使用 Basic Pitch 进行音频转符号化音乐数据
"""
import os
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

import librosa

from app.utils.logger import setup_logger

# 设置日志记录器
logger = setup_logger("audio_processor")

MIN_DURATION_SECONDS = 0.08
MIN_MIDI_PITCH = 36
MAX_MIDI_PITCH = 84
DEFAULT_TEMPO = 120
DEFAULT_TIME_SIGNATURE = [4, 4]
NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
JIANPU_MAP = {
    "C": "1",
    "C#": "1#",
    "D": "2",
    "D#": "2#",
    "E": "3",
    "F": "4",
    "F#": "4#",
    "G": "5",
    "G#": "5#",
    "A": "6",
    "A#": "6#",
    "B": "7",
}


def process_audio_file(audio_path: str) -> Dict[str, Any]:
    """
    音频处理主入口。
    优先使用 Basic Pitch 进行推理；如失败则回退到默认旋律。
    """
    start_time = time.perf_counter()
    logger.info(f"Starting audio processing for: {audio_path}")

    try:
        if not os.path.exists(audio_path):
            logger.error(f"Audio file not found: {audio_path}")
            raise FileNotFoundError(f"文件不存在: {audio_path}")

        duration, sample_rate = _load_audio_metadata(audio_path)
        logger.info(f"Audio metadata loaded - Duration: {duration:.2f}s, Sample rate: {sample_rate}")

        note_events = _run_basic_pitch_inference(audio_path)
        logger.info(f"Basic Pitch inference completed. Raw notes detected: {len(note_events)}")

        filtered_note_events = _filter_note_events_for_melody(note_events)
        logger.info(
            "Basic Pitch melody reduction completed. "
            f"Raw notes: {len(note_events)}, filtered notes: {len(filtered_note_events)}"
        )

        midi_data = convert_basic_pitch_to_midi(filtered_note_events)
        notation_data = build_notation_data(midi_data)

        elapsed = time.perf_counter() - start_time
        logger.info(
            "Audio processing completed successfully. "
            f"Algorithm: basic_pitch, Notes detected: {len(notation_data['notes'])}, Elapsed: {elapsed:.2f}s"
        )

        return _build_processing_result(
            midi_data=midi_data,
            notation_data=notation_data,
            duration=duration,
            sample_rate=sample_rate,
            fallback_used=False,
            message="音频处理完成",
        )

    except Exception as error:
        logger.error(f"Audio processing failed, switching to fallback: {str(error)}", exc_info=True)
        return _get_default_midi_result(str(error))


def _load_audio_metadata(audio_path: str) -> tuple[float, int]:
    """加载音频元信息，仅用于时长与采样率展示。"""
    y, sample_rate = librosa.load(audio_path, sr=44100, mono=True)
    duration = float(librosa.get_duration(y=y, sr=sample_rate))
    return duration, sample_rate


def _run_basic_pitch_inference(audio_path: str) -> List[Any]:
    """懒加载 Basic Pitch，避免模块未安装时在导入阶段失败。"""
    from basic_pitch.inference import predict

    model_output, midi_data, note_events = predict(audio_path)
    return list(note_events or [])


def _normalize_note_event(note_event: Any) -> Optional[Dict[str, float]]:
    """将 Basic Pitch note_event 统一成内部结构。"""
    if isinstance(note_event, dict):
        start_time = float(note_event.get("start_time", 0.0))
        end_time = float(note_event.get("end_time", start_time))
        pitch = int(note_event.get("pitch", 0))
        amplitude = float(note_event.get("amplitude", note_event.get("velocity", 0.5)))
    elif isinstance(note_event, (list, tuple)) and len(note_event) >= 4:
        start_time = float(note_event[0])
        end_time = float(note_event[1])
        pitch = int(note_event[2])
        amplitude = float(note_event[3])
    else:
        return None

    duration = max(0.0, end_time - start_time)
    return {
        "start_time": start_time,
        "end_time": end_time,
        "duration": duration,
        "pitch": pitch,
        "amplitude": amplitude,
    }


def _filter_note_events_for_melody(note_events: Iterable[Any]) -> List[Dict[str, float]]:
    """
    对 Basic Pitch 原始音符做主旋律收敛。
    规则：过滤过短/超音域音符，并在重叠区间内保留幅度最高的音符。
    """
    normalized_events: List[Dict[str, float]] = []
    for raw_event in note_events:
        event = _normalize_note_event(raw_event)
        if not event:
            continue
        if event["duration"] < MIN_DURATION_SECONDS:
            continue
        if event["pitch"] < MIN_MIDI_PITCH or event["pitch"] > MAX_MIDI_PITCH:
            continue
        normalized_events.append(event)

    normalized_events.sort(key=lambda item: (item["start_time"], -item["amplitude"], item["pitch"]))
    if not normalized_events:
        return []

    melody_events: List[Dict[str, float]] = []
    current_best = normalized_events[0]
    current_cluster_end = current_best["end_time"]

    for event in normalized_events[1:]:
        if event["start_time"] < current_cluster_end:
            current_cluster_end = max(current_cluster_end, event["end_time"])
            if event["amplitude"] > current_best["amplitude"]:
                current_best = event
            continue

        melody_events.append(current_best)
        current_best = event
        current_cluster_end = event["end_time"]

    melody_events.append(current_best)
    return melody_events


def _build_processing_result(
    midi_data: Dict[str, Any],
    notation_data: Dict[str, Any],
    duration: float,
    sample_rate: int,
    fallback_used: bool,
    message: str,
) -> Dict[str, Any]:
    note_count = len(notation_data.get("notes", []))
    return {
        "status": "success",
        "message": message,
        "data": {
            "midi": midi_data,
            "notation": notation_data,
            "duration": duration,
            "sample_rate": sample_rate,
            "notes_detected": note_count,
            "algorithm": "basic_pitch",
            "fallback_used": fallback_used,
        },
    }


def _get_default_midi_result(reason: str = "") -> Dict[str, Any]:
    """
    返回默认的 MIDI 与可编辑简谱结果（作为后备方案）。
    """
    logger.info("Using default MIDI melody as fallback")
    if reason:
        logger.info(f"Fallback reason: {reason}")

    midi_data = {
        "tracks": [
            {
                "name": "Piano",
                "notes": [
                    {"note": 60, "velocity": 64, "time": 0.0, "duration": 0.5},
                    {"note": 64, "velocity": 64, "time": 1.0, "duration": 0.5},
                    {"note": 67, "velocity": 64, "time": 2.0, "duration": 0.5},
                    {"note": 69, "velocity": 64, "time": 3.0, "duration": 0.5},
                    {"note": 67, "velocity": 64, "time": 4.0, "duration": 0.5},
                    {"note": 64, "velocity": 64, "time": 5.0, "duration": 0.5},
                    {"note": 60, "velocity": 64, "time": 6.0, "duration": 0.5},
                ],
            }
        ],
        "tempo": DEFAULT_TEMPO,
        "time_signature": DEFAULT_TIME_SIGNATURE,
    }
    notation_data = build_notation_data(midi_data)

    return _build_processing_result(
        midi_data=midi_data,
        notation_data=notation_data,
        duration=7.0,
        sample_rate=44100,
        fallback_used=True,
        message="音频处理完成（使用默认旋律）",
    )


def convert_basic_pitch_to_midi(note_events: Iterable[Any]) -> Dict[str, Any]:
    """
    将 Basic Pitch 的 note_events 转换为项目内部 MIDI JSON 结构。
    """
    midi_notes: List[Dict[str, Any]] = []
    for event in note_events:
        normalized = event if isinstance(event, dict) and "pitch" in event else _normalize_note_event(event)
        if not normalized:
            continue

        velocity = int(max(1, min(127, round(normalized["amplitude"] * 127))))
        midi_notes.append(
            {
                "note": int(normalized["pitch"]),
                "velocity": velocity,
                "time": float(normalized["start_time"]),
                "duration": max(float(normalized["duration"]), MIN_DURATION_SECONDS),
            }
        )

    midi_notes.sort(key=lambda item: (item["time"], item["note"]))
    return {
        "tracks": [
            {
                "name": "Piano",
                "notes": midi_notes,
            }
        ],
        "tempo": DEFAULT_TEMPO,
        "time_signature": DEFAULT_TIME_SIGNATURE,
    }


def build_notation_data(midi_data: Dict[str, Any]) -> Dict[str, Any]:
    """从 MIDI JSON 构建可编辑简谱结构。"""
    notes = []
    for track in midi_data.get("tracks", []):
        for note_data in track.get("notes", []):
            midi_pitch = int(note_data["note"])
            pitch_name = _midi_to_pitch_name(midi_pitch)
            note_name = NOTE_NAMES[midi_pitch % 12]
            notes.append(
                {
                    "midi": midi_pitch,
                    "pitch_name": pitch_name,
                    "jianpu": JIANPU_MAP[note_name],
                    "accidental": "#" if "#" in note_name else "",
                    "octave": (midi_pitch // 12) - 1,
                    "start_time": float(note_data.get("time", 0.0)),
                    "duration": float(note_data.get("duration", MIN_DURATION_SECONDS)),
                    "velocity": int(note_data.get("velocity", 64)),
                }
            )

    notes.sort(key=lambda item: (item["start_time"], item["midi"]))
    return {
        "format": "jianpu-editable-v1",
        "notes": notes,
    }


def _midi_to_pitch_name(midi_pitch: int) -> str:
    note_name = NOTE_NAMES[midi_pitch % 12]
    octave = (midi_pitch // 12) - 1
    return f"{note_name}{octave}"


def get_notes_from_midi(midi_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """兼容旧接口：从 MIDI 数据提取音符信息供前端使用。"""
    notation_data = build_notation_data(midi_data)
    return [
        {
            "pitch": note["midi"],
            "pitch_name": note["pitch_name"],
            "start_time": note["start_time"],
            "duration": note["duration"],
            "velocity": note["velocity"],
            "jianpu": note["jianpu"],
            "accidental": note["accidental"],
            "octave": note["octave"],
        }
        for note in notation_data["notes"]
    ]


def create_midi_file(midi_data: Dict[str, Any], output_path: str) -> Path:
    """
    根据 MIDI 数据创建实际的 MIDI 文件。
    """
    from mido import Message, MidiFile, MidiTrack

    mid = MidiFile()
    track = MidiTrack()
    mid.tracks.append(track)

    tempo = midi_data.get("tempo", DEFAULT_TEMPO)
    track.append(Message("program_change", program=0, time=0))

    current_time = 0.0
    for note in midi_data["tracks"][0]["notes"]:
        note_start = float(note["time"])
        note_duration = float(note.get("duration", MIN_DURATION_SECONDS))
        time_offset = int((note_start - current_time) * 480 / (60 / tempo))
        track.append(
            Message(
                "note_on",
                note=int(note["note"]),
                velocity=int(note["velocity"]),
                time=max(0, time_offset),
            )
        )

        duration_ticks = int(note_duration * 480 / (60 / tempo))
        track.append(
            Message(
                "note_off",
                note=int(note["note"]),
                velocity=0,
                time=max(1, duration_ticks),
            )
        )

        current_time = note_start + note_duration

    output = Path(output_path)
    mid.save(str(output))
    return output
