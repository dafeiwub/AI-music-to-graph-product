import React from 'react';

function AudioPlayer({ audioFile }) {
  return (
    <div className="bg-gray-50 rounded-lg p-6">
      <div className="flex items-center space-x-4">
        <button className="w-12 h-12 bg-blue-500 text-white rounded-full flex items-center justify-center hover:bg-blue-600">
          <svg
            className="w-6 h-6"
            fill="currentColor"
            viewBox="0 0 24 24"
          >
            <path d="M8 5v14l11-7z" />
          </svg>
        </button>

        <div className="flex-1">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-medium text-gray-900">
              {audioFile?.name || '音频文件'}
            </span>
            <span className="text-sm text-gray-500">10.0秒</span>
          </div>

          <div className="w-full bg-gray-200 rounded-full h-2">
            <div className="bg-blue-500 h-2 rounded-full" style={{ width: '30%' }}></div>
          </div>
        </div>

        <div className="flex items-center space-x-2">
          <button className="text-gray-500 hover:text-gray-700">
            <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
              <path d="M6 6h2v12H6zm3.5 6l8.5 6V6z" />
            </svg>
          </button>
          <button className="text-gray-500 hover:text-gray-700">
            <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
              <path d="M18 10v4l-2-1-2 1v-4l2 1zm-8 0v4L8 13l-2 1v-4l2 1zm-8 0v4l-2-1-2 1v-4l2 1z" />
            </svg>
          </button>
        </div>
      </div>
    </div>
  );
}

export default AudioPlayer;