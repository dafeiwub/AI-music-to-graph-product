import React from 'react';
import AudioPlayer from './AudioPlayer';
import SheetMusic from './SheetMusic';
import JianpuNotation from './JianpuNotation';

function ResultSection({ audioFile, transcriptionResult, onNewUpload }) {
  return (
    <div className="max-w-7xl mx-auto">
      <div className="bg-white rounded-lg shadow-lg p-8 mb-8">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-semibold text-gray-900">处理结果</h2>
          <button
            onClick={onNewUpload}
            className="px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600"
          >
            上传新文件
          </button>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* 左侧：音频播放器 */}
          <div>
            <h3 className="text-lg font-medium text-gray-900 mb-4">音频播放</h3>
            <AudioPlayer audioFile={audioFile} />
          </div>

          {/* 右侧：五线谱 */}
          <div>
            <h3 className="text-lg font-medium text-gray-900 mb-4">五线谱</h3>
            <SheetMusic transcriptionResult={transcriptionResult} />
          </div>
        </div>

        {/* 简谱 */}
        <div className="mt-8">
          <JianpuNotation transcriptionResult={transcriptionResult} />
        </div>

        {/* 导出按钮 */}
        <div className="mt-8 flex justify-center space-x-4">
          <button className="px-6 py-2 bg-green-500 text-white rounded-md hover:bg-green-600">
            下载MIDI
          </button>
          <button className="px-6 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600">
            下载PDF
          </button>
          <button className="px-6 py-2 bg-purple-500 text-white rounded-md hover:bg-purple-600">
            下载MusicXML
          </button>
        </div>
      </div>
    </div>
  );
}

export default ResultSection;