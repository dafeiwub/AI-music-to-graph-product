"""
音频处理模块单元测试
"""
import os
import tempfile

import numpy as np
import soundfile as sf

from app.services import audio_processor
from app.services.audio_processor import (
    build_notation_data,
    convert_basic_pitch_to_midi,
    process_audio_file,
)


class TestAudioProcessor:
    """音频处理模块测试类"""

    def test_process_audio_file_success_with_basic_pitch(self, monkeypatch):
        """测试 Basic Pitch 成功路径"""
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
            sample_rate = 44100
            duration = 2
            t = np.linspace(0.0, duration, int(sample_rate * duration), endpoint=False)
            x = 0.5 * np.sin(2 * np.pi * 440.0 * t)
            sf.write(tmp_file.name, x, sample_rate)
            audio_path = tmp_file.name

        mock_note_events = [
            (0.0, 0.5, 60, 0.90),
            (0.6, 1.1, 62, 0.80),
            (1.2, 1.7, 64, 0.85),
        ]
        monkeypatch.setattr(audio_processor, '_run_basic_pitch_inference', lambda path: mock_note_events)

        try:
            result = process_audio_file(audio_path)
            assert result['status'] == 'success'
            assert result['data']['algorithm'] == 'basic_pitch'
            assert result['data']['fallback_used'] is False
            assert result['data']['notes_detected'] == 3
            assert result['data']['midi']['tracks'][0]['notes'][0]['note'] == 60
            assert result['data']['notation']['format'] == 'jianpu-editable-v1'
            assert result['data']['notation']['notes'][0]['pitch_name'] == 'C4'
            assert result['data']['notation']['notes'][0]['jianpu'] == '1'
        finally:
            if os.path.exists(audio_path):
                os.remove(audio_path)

    def test_process_audio_file_fallback_when_basic_pitch_fails(self, monkeypatch):
        """测试 Basic Pitch 失败时走 fallback"""
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
            sample_rate = 44100
            duration = 1
            t = np.linspace(0.0, duration, int(sample_rate * duration), endpoint=False)
            x = 0.5 * np.sin(2 * np.pi * 440.0 * t)
            sf.write(tmp_file.name, x, sample_rate)
            audio_path = tmp_file.name

        def raise_error(_path):
            raise RuntimeError('basic pitch unavailable')

        monkeypatch.setattr(audio_processor, '_run_basic_pitch_inference', raise_error)

        try:
            result = process_audio_file(audio_path)
            assert result['status'] == 'success'
            assert result['data']['fallback_used'] is True
            assert result['data']['algorithm'] == 'basic_pitch'
            assert result['data']['notation']['format'] == 'jianpu-editable-v1'
            assert len(result['data']['notation']['notes']) > 0
        finally:
            if os.path.exists(audio_path):
                os.remove(audio_path)

    def test_melody_filter_keeps_strongest_overlapping_note(self):
        """测试重叠音符会收敛为单主旋律"""
        note_events = [
            (0.0, 0.5, 60, 0.40),
            (0.1, 0.4, 64, 0.90),
            (0.6, 1.0, 67, 0.70),
        ]

        midi_data = convert_basic_pitch_to_midi(audio_processor._filter_note_events_for_melody(note_events))
        notes = midi_data['tracks'][0]['notes']

        assert len(notes) == 2
        assert notes[0]['note'] == 64
        assert notes[1]['note'] == 67

    def test_build_notation_data_maps_pitch_to_editable_jianpu(self):
        """测试 MIDI 到可编辑简谱结构的映射"""
        midi_data = {
            'tracks': [
                {
                    'name': 'Piano',
                    'notes': [
                        {'note': 60, 'velocity': 80, 'time': 0.0, 'duration': 0.5},
                        {'note': 61, 'velocity': 70, 'time': 0.5, 'duration': 0.5},
                    ],
                }
            ],
            'tempo': 120,
            'time_signature': [4, 4],
        }

        notation = build_notation_data(midi_data)

        assert notation['format'] == 'jianpu-editable-v1'
        assert notation['notes'][0]['pitch_name'] == 'C4'
        assert notation['notes'][0]['jianpu'] == '1'
        assert notation['notes'][0]['accidental'] == ''
        assert notation['notes'][1]['pitch_name'] == 'C#4'
        assert notation['notes'][1]['jianpu'] == '1#'
        assert notation['notes'][1]['accidental'] == '#'
