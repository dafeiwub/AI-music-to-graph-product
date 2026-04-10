"""
音频文件上传API
"""
from datetime import datetime
from typing import Any, Dict
import os

from fastapi import APIRouter, File, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse

from app.services.audio_processor import process_audio_file
from app.services.midi_converter import convert_to_midi
from app.services.musicxml_converter import convert_to_musicxml
from app.utils.logger import get_request_info, log_api_call, setup_logger

# 设置日志记录器
logger = setup_logger("api_upload")
api_logger = setup_logger("api")

router = APIRouter()


@router.post("/upload")
async def upload_audio_file(request: Request, file: UploadFile = File(...)):
    """
    上传音频文件并开始处理
    """
    request_info = get_request_info(request)
    temp_path = None

    try:
        logger.info(f"Starting file upload: {file.filename}")

        if not file.filename.lower().endswith((".mp3", ".wav")):
            logger.warning(f"Invalid file type: {file.filename}")
            raise HTTPException(status_code=400, detail="不支持的文件类型，只支持MP3和WAV格式")

        file_size = len(await file.read())
        if file_size > 10 * 1024 * 1024:
            logger.warning(f"File too large: {file_size} bytes")
            raise HTTPException(status_code=400, detail="文件大小不能超过10MB")

        await file.seek(0)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        temp_dir = "temp"
        os.makedirs(temp_dir, exist_ok=True)
        temp_path = os.path.join(temp_dir, f"{timestamp}_{file.filename}")

        logger.info(f"Saving temporary file: {temp_path}")

        with open(temp_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)

        logger.info("Starting audio processing...")
        result = process_audio_file(temp_path)

        logger.info(
            f"Audio processing completed successfully. Notes detected: {result.get('data', {}).get('notes_detected', 0)}"
        )

        os.remove(temp_path)
        logger.info("Temporary file cleaned up")

        log_api_call(
            logger=api_logger,
            endpoint="/api/upload",
            request_info=request_info,
            response_status=200,
        )

        return JSONResponse(content=result, status_code=200)

    except HTTPException as http_e:
        log_api_call(
            logger=api_logger,
            endpoint="/api/upload",
            request_info=request_info,
            response_status=http_e.status_code,
            error=http_e.detail,
        )
        raise

    except Exception as e:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
            logger.info("Temporary file cleaned up after error")

        log_api_call(
            logger=api_logger,
            endpoint="/api/upload",
            request_info=request_info,
            response_status=500,
            error=str(e),
        )
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-musicxml")
async def generate_musicxml(midi_data: Dict[str, Any]):
    """
    生成MusicXML文件
    """
    try:
        xml_content = convert_to_musicxml(midi_data)
        return {
            "status": "success",
            "data": {
                "musicxml": xml_content,
                "size": len(xml_content),
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """健康检查接口"""
    return {"status": "healthy", "service": "audio_transcriber"}
