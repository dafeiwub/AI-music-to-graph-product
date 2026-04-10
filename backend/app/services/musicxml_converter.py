"""
MusicXML转换服务
将MIDI转换为MusicXML格式
"""
from typing import Any, Dict

from music21 import meter, note, stream, tempo
from music21.musicxml.m21ToXml import GeneralObjectExporter


def convert_to_musicxml(midi_data: Dict[str, Any]) -> str:
    """
    将MIDI数据转换为MusicXML格式
    """
    try:
        if "tracks" not in midi_data or not isinstance(midi_data["tracks"], list):
            raise ValueError("缺少有效的tracks字段")

        score = stream.Score()
        score.append(tempo.MetronomeMark(number=midi_data.get("tempo", 120)))

        time_signature = midi_data.get("time_signature", (4, 4))
        if not isinstance(time_signature, (list, tuple)) or len(time_signature) != 2:
            raise ValueError("time_signature格式无效")
        score.append(meter.TimeSignature(f"{time_signature[0]}/{time_signature[1]}"))

        for index, track_data in enumerate(midi_data["tracks"], start=1):
            track = stream.Part()
            track_name = track_data.get("name", f"Track {index}")
            track.id = f"track_{index}"
            track.partName = track_name

            for note_data in track_data.get("notes", []):
                current_note = note.Note()
                current_note.pitch.midi = note_data["note"]
                current_note.duration.quarterLength = note_data.get("duration", 1.0)
                current_note.offset = note_data.get("time", 0)
                track.insert(current_note.offset, current_note)

            score.append(track)

        xml_bytes = GeneralObjectExporter(score).parse()
        return xml_bytes.decode("utf-8")

    except Exception as e:
        raise Exception(f"MusicXML转换失败: {str(e)}")
