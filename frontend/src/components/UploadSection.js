import React, { useState } from 'react';
import { uploadAudioFile } from '../services/apiService';

function UploadSection({ onUploadComplete }) {
  const [isDragging, setIsDragging] = useState(false);
  const [fileName, setFileName] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState('');

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);

    const files = e.dataTransfer.files;
    if (files.length > 0) {
      handleFile(files[0]);
    }
  };

  const handleFileSelect = (e) => {
    const files = e.target.files;
    if (files.length > 0) {
      handleFile(files[0]);
    }
  };

  const handleFile = async (file) => {
    // 验证文件类型
    if (!file.name.toLowerCase().endsWith('.mp3') && !file.name.toLowerCase().endsWith('.wav')) {
      setError('只支持MP3和WAV格式');
      return;
    }

    // 验证文件大小（10MB）
    if (file.size > 10 * 1024 * 1024) {
      setError('文件大小不能超过10MB');
      return;
    }

    setFileName(file.name);
    setIsProcessing(true);
    setError('');

    try {
      // 调用后端API
      const result = await uploadAudioFile(file);

      onUploadComplete(file, result);
    } catch (error) {
      setError('处理失败: ' + error.message);
      setIsProcessing(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto">
      <div className="bg-white rounded-lg shadow-lg p-8">
        <h2 className="text-2xl font-semibold text-gray-900 mb-6">上传音频文件</h2>

        <div
          className={`border-2 border-dashed rounded-lg p-12 text-center ${
            isDragging ? 'border-blue-500 bg-blue-50' : 'border-gray-300 bg-gray-50'
          }`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
        >
          <div className="flex flex-col items-center">
            <svg
              className="w-12 h-12 text-gray-400 mb-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
              />
            </svg>

            <p className="text-lg text-gray-600 mb-2">
              {fileName || '拖放音频文件到这里，或点击选择文件'}
            </p>

            <p className="text-sm text-gray-500 mb-4">
              支持MP3、WAV格式，最大10MB
            </p>

            <label className="cursor-pointer">
              <input
                type="file"
                className="hidden"
                accept=".mp3,.wav"
                onChange={handleFileSelect}
              />
              <span className="inline-block px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600">
                选择文件
              </span>
            </label>
          </div>
        </div>

        {error && (
          <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-md">
            <p className="text-sm text-red-600">{error}</p>
          </div>
        )}

        {isProcessing && (
          <div className="mt-6 text-center">
            <div className="inline-flex items-center">
              <svg
                className="animate-spin h-5 w-5 text-blue-500 mr-3"
                fill="none"
                viewBox="0 0 24 24"
              >
                <circle
                  className="opacity-25"
                  cx={12}
                  cy={12}
                  r={10}
                  stroke="currentColor"
                  strokeWidth={4}
                />
                <path
                  className="opacity-75"
                  fill="currentColor"
                  d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                />
              </svg>
              <span className="text-gray-700">正在处理音频...</span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default UploadSection;