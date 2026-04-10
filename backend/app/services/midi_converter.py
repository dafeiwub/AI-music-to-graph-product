"""
MIDI转换服务
将Basic Pitch生成的MIDI转换为标准格式
"""
from mido import MidiFile, MidiTrack, Message
import json
from typing import Dict, Any

def convert_to_midi(midi_path: str) -> Dict[str, Any]:
    """
    读取MIDI文件并转换为标准格式
    """
    try:
        midi_file = MidiFile(midi_path)

        midi_data = {
            "tracks": [],
            "tempo": 120,  # 默认tempo
            "time_signature": (4, 4)  # 默认4/4拍
        }

        for i, track in enumerate(midi_file.tracks):
            track_data = {
                "name": track.name,
                "notes": []
            }

            for msg in track:
                if msg.type == 'note_on':
                    track_data["notes"].append({
                        "note": msg.note,
                        "velocity": msg.velocity,
                        "time": float(msg.time)
                    })

            midi_data["tracks"].append(track_data)

        return midi_data

    except Exception as e:
        raise Exception(f"MIDI转换失败: {str(e)}")