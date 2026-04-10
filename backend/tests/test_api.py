"""
测试 FastAPI 基础功能
"""
import io

from fastapi.testclient import TestClient

from app.main import app
from app.api import upload as upload_api


client = TestClient(app)


class TestBasicEndpoints:
    """测试基础端点"""

    def test_root_endpoint(self):
        """测试根路径"""
        response = client.get('/')
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'ok'

    def test_health_check(self):
        """测试健康检查"""
        response = client.get('/health')
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'healthy'


class TestUploadEndpoint:
    """测试上传端点"""

    def test_upload_success_preserves_response_shape(self, monkeypatch):
        """测试合法上传时仍返回兼容结构，并包含 notation 字段"""
        def fake_process_audio_file(_path):
            return {
                'status': 'success',
                'message': '音频处理完成',
                'data': {
                    'midi': {
                        'tracks': [
                            {
                                'name': 'Piano',
                                'notes': [
                                    {'note': 60, 'velocity': 64, 'time': 0.0, 'duration': 0.5},
                                ],
                            }
                        ],
                        'tempo': 120,
                        'time_signature': [4, 4],
                    },
                    'notation': {
                        'format': 'jianpu-editable-v1',
                        'notes': [
                            {
                                'midi': 60,
                                'pitch_name': 'C4',
                                'jianpu': '1',
                                'accidental': '',
                                'octave': 4,
                                'start_time': 0.0,
                                'duration': 0.5,
                                'velocity': 64,
                            }
                        ],
                    },
                    'duration': 1.0,
                    'sample_rate': 44100,
                    'notes_detected': 1,
                    'algorithm': 'basic_pitch',
                    'fallback_used': False,
                },
            }

        monkeypatch.setattr(upload_api, 'process_audio_file', fake_process_audio_file)
        fake_audio = io.BytesIO(b'fake wav payload')

        response = client.post(
            '/api/upload',
            files={'file': ('test.wav', fake_audio, 'audio/wav')},
        )

        assert response.status_code == 200
        data = response.json()
        assert data['data']['midi']['tracks'][0]['notes'][0]['note'] == 60
        assert data['data']['notation']['format'] == 'jianpu-editable-v1'
        assert data['data']['algorithm'] == 'basic_pitch'
        assert data['data']['fallback_used'] is False

    def test_upload_invalid_file_type(self):
        """测试上传不支持的文件类型"""
        fake_file = io.BytesIO(b'not an audio file')
        fake_file.name = 'test.txt'

        response = client.post(
            '/api/upload',
            files={'file': ('test.txt', fake_file, 'text/plain')}
        )
        assert response.status_code == 400
        assert '不支持的文件类型' in response.json()['detail']

    def test_upload_missing_file(self):
        """测试缺少文件参数"""
        response = client.post('/api/upload')
        assert response.status_code == 422

    def test_status_not_found(self):
        """测试查询不存在的任务"""
        response = client.get('/api/status/nonexistent-task-id')
        assert response.status_code == 404
