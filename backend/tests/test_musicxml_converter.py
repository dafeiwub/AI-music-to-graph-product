"""
MusicXML转换模块单元测试
"""
import pytest
from app.services.musicxml_converter import convert_to_musicxml
from typing import Dict, Any

class TestMusicXMLConverter:
    """MusicXML转换模块测试类"""

    def create_test_midi_data(self) -> Dict[str, Any]:
        """创建测试MIDI数据"""
        return {
            "tracks": [
                {
                    "name": "Track 1",
                    "notes": [
                        {"note": 60, "velocity": 64, "time": 0.5},
                        {"note": 62, "velocity": 64, "time": 0.5}
                    ]
                }
            ],
            "tempo": 120,
            "time_signature": (4, 4)
        }

    def test_convert_to_musicxml_success(self):
        """测试MusicXML转换成功"""
        midi_data = self.create_test_midi_data()

        result = convert_to_musicxml(midi_data)

        assert isinstance(result, str)
        assert "<score-partwise" in result
        assert "Track 1" in result
        assert "<step>C</step>" in result
        assert "<step>D</step>" in result
        assert result.count("<octave>4</octave>") >= 2

    def test_convert_to_musicxml_empty_data(self):
        """测试空MIDI数据"""
        midi_data = {
            "tracks": [],
            "tempo": 120,
            "time_signature": (4, 4)
        }

        result = convert_to_musicxml(midi_data)

        assert isinstance(result, str)
        assert "<score-partwise" in result

    def test_convert_to_musicxml_invalid_data(self):
        """测试无效MIDI数据"""
        midi_data = {
            "invalid_field": "value"
        }

        with pytest.raises(Exception):
            convert_to_musicxml(midi_data)
