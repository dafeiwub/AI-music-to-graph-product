"""
MIDI转换模块单元测试
"""
import pytest
import os
import tempfile
import json
from mido import MidiFile, MidiTrack, Message
from app.services.midi_converter import convert_to_midi

class TestMIDIConverter:
    """MIDI转换模块测试类"""

    def create_test_midi_file(self, file_path: str):
        """创建测试MIDI文件"""
        mid = MidiFile()
        track = MidiTrack()
        mid.tracks.append(track)

        # 添加一些音符
        track.append(Message('note_on', note=60, velocity=64, time=0))
        track.append(Message('note_off', note=60, velocity=64, time=480))
        track.append(Message('note_on', note=62, velocity=64, time=0))
        track.append(Message('note_off', note=62, velocity=64, time=480))

        mid.save(file_path)

    def test_convert_to_midi_success(self):
        """测试MIDI转换成功"""
        with tempfile.NamedTemporaryFile(suffix='.mid', delete=False) as tmp_file:
            midi_path = tmp_file.name
            self.create_test_midi_file(midi_path)

        try:
            # 测试转换
            result = convert_to_midi(midi_path)

            # 验证结果
            assert isinstance(result, dict)
            assert "tracks" in result
            assert len(result["tracks"]) > 0
            assert "tempo" in result
            assert "time_signature" in result

            # 验证音轨数据
            for track in result["tracks"]:
                assert "name" in track
                assert "notes" in track
                assert isinstance(track["notes"], list)

        finally:
            # 清理临时文件
            if os.path.exists(midi_path):
                os.remove(midi_path)

    def test_convert_to_midi_invalid_file(self):
        """测试无效MIDI文件"""
        with tempfile.NamedTemporaryFile(suffix='.mid', delete=False) as tmp_file:
            tmp_file.write(b"invalid midi data")
            midi_path = tmp_file.name

        try:
            # 应该抛出异常
            with pytest.raises(Exception):
                convert_to_midi(midi_path)

        finally:
            # 清理临时文件
            if os.path.exists(midi_path):
                os.remove(midi_path)

    def test_convert_to_midi_empty_file(self):
        """测试空MIDI文件"""
        with tempfile.NamedTemporaryFile(suffix='.mid', delete=False) as tmp_file:
            midi_path = tmp_file.name

        try:
            # 应该抛出异常
            with pytest.raises(Exception):
                convert_to_midi(midi_path)

        finally:
            # 清理临时文件
            if os.path.exists(midi_path):
                os.remove(midi_path)