import React from 'react';

function JianpuNotation({ transcriptionResult }) {
  // MIDI音高到简谱数字的映射
  const midiToJianpu = (midiPitch) => {
    const noteNumbers = {
      60: '1',  // C4
      61: '1#', // C#4
      62: '2',  // D4
      63: '2#', // D#4
      64: '3',  // E4
      65: '4',  // F4
      66: '4#', // F#4
      67: '5',  // G4
      68: '5#', // G#4
      69: '6',  // A4
      70: '6#', // A#4
      71: '7',  // B4
      72: '1',  // C5
      73: '1#', // C#5
      74: '2',  // D5
      75: '2#', // D#5
      76: '3',  // E5
      77: '4',  // F5
      78: '4#', // F#5
      79: '5',  // G5
      80: '5#', // G#5
      81: '6',  // A5
      82: '6#', // A#5
      83: '7',  // B5
      84: '1',  // C6
    };
    return noteNumbers[midiPitch] || '?';
  };

  // 获取音符时值的CSS类
  const getDurationClass = (duration) => {
    if (duration >= 4) return 'text-2xl font-bold';  // 全音符
    if (duration >= 2) return 'text-xl font-semibold'; // 二分音符
    if (duration >= 1) return 'text-lg';              // 四分音符
    if (duration >= 0.5) return 'text-base';          // 八分音符
    return 'text-sm';                                // 十六分音符
  };

  // 获取音符时值的下划线样式
  const getUnderlineClass = (duration) => {
    if (duration >= 4) return 'border-t-2 border-gray-800 w-8 h-8';  // 全音符
    if (duration >= 2) return 'border-t-2 border-gray-800 w-8 h-8';  // 二分音符
    if (duration >= 1) return '';                                     // 四分音符
    if (duration >= 0.5) return 'border-b-2 border-gray-800';         // 八分音符
    return 'border-b-2 border-gray-800';                             // 十六分音符
  };

  const renderJianpuLine = (notes) => {
    if (!notes || notes.length === 0) return null;

    // 按时间分组音符
    const timeGroups = {};
    notes.forEach(note => {
      if (!timeGroups[note.time]) {
        timeGroups[note.time] = [];
      }
      timeGroups[note.time].push(note);
    });

    // 按时间顺序排序
    const sortedTimes = Object.keys(timeGroups).sort((a, b) => parseFloat(a) - parseFloat(b));

    return (
      <div className="jianpu-line flex items-center space-x-2 mb-2">
        {sortedTimes.map((time, index) => (
          <React.Fragment key={time}>
            {index > 0 && <span className="mx-1">|</span>}
            <div className="flex items-center space-x-1">
              {timeGroups[time].map((note, noteIndex) => (
                <div key={noteIndex} className="relative">
                  <span className={`${getDurationClass(note.duration)} inline-block relative`}>
                    {midiToJianpu(note.note)}
                    {note.duration < 1 && (
                      <span className={getUnderlineClass(note.duration)}></span>
                    )}
                  </span>
                  {note.duration > 2 && (
                    <span className="absolute -right-2 top-1/2 transform -translate-y-1/2 text-sm">
                      0
                    </span>
                  )}
                </div>
              ))}
            </div>
          </React.Fragment>
        ))}
      </div>
    );
  };

  if (!transcriptionResult || !transcriptionResult.data?.midi) {
    return (
      <div className="bg-gray-50 rounded-lg p-6">
        <h3 className="text-xl font-semibold mb-4">简谱</h3>
        <p className="text-gray-500">暂无数据</p>
      </div>
    );
  }

  const midiData = transcriptionResult.data.midi;
  const track = midiData.tracks[0];
  const notes = track ? track.notes : [];

  return (
    <div className="bg-gray-50 rounded-lg p-6">
      <h3 className="text-xl font-semibold mb-4">简谱</h3>
      <div className="jianpu-container text-center">
        {renderJianpuLine(notes)}
        <div className="mt-4 text-sm text-gray-600">
          <p>调号: 1=C | 拍号: 4/4 | 速度: {midiData.tempo} BPM</p>
          {transcriptionResult?.data?.notes_detected && (
            <p className="mt-2">检测到 {transcriptionResult.data.notes_detected} 个音符</p>
          )}
        </div>
      </div>
    </div>
  );
}

export default JianpuNotation;