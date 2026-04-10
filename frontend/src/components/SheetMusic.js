import React, { useEffect, useRef } from 'react';
import Vex from 'vexflow';

function SheetMusic({ transcriptionResult }) {
  const containerRef = useRef(null);

  // MIDI音高到音符名称的映射
  const midiToNoteName = (midiPitch) => {
    const noteNames = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'];
    const octave = Math.floor(midiPitch / 12) - 1;
    const noteIndex = midiPitch % 12;
    return `${noteNames[noteIndex]}${octave}`;
  };

  // VexFlow音符类型映射
  const getVexFlowDuration = (duration) => {
    if (duration >= 4) return 'w';
    if (duration >= 2) return 'h';
    if (duration >= 1) return 'q';
    if (duration >= 0.5) return '8';
    if (duration >= 0.25) return '16';
    return '32';
  };

  useEffect(() => {
    if (!containerRef.current || !transcriptionResult) return;

    // 清除之前的渲染
    containerRef.current.innerHTML = '';

    // 初始化VexFlow
    const { Factory, Formatter } = Vex.Flow;

    const vf = new Factory({
      renderer: {
        elementId: containerRef.current.id,
        width: 1000,
        height: 300
      }
    });

    const score = vf.EasyScore();
    const system = vf.System();

    // 获取MIDI数据
    const midiData = transcriptionResult.data?.midi;
    if (!midiData || !midiData.tracks) return;

    // 获取第一个轨道的音符
    const track = midiData.tracks[0];
    if (!track.notes || track.notes.length === 0) return;

    // 按时间排序音符
    const sortedNotes = [...track.notes].sort((a, b) => a.time - b.time);

    // 将MIDI音符转换为VexFlow音符
    const vexNotes = sortedNotes.map(noteData => {
      const noteName = midiToNoteName(noteData.note);
      const duration = getVexFlowDuration(noteData.duration);

      return score.note(noteName, {
        duration: duration,
        dots: Math.floor(noteData.duration / 0.5) - 1, // 计算符点数量
        stem_direction: noteData.pitch > 60 ? 1 : -1
      });
    });

    // 创建五线谱
    const stave = system.addStave({
      voices: [vf.Voice().addTickables(vexNotes)]
    })
      .addClef('treble')
      .addTimeSignature('4/4');

    // 添加声部到系统
    system.addVoice(vf.Voice().addTickables(vexNotes));

    // 渲染
    vf.draw();
  }, [transcriptionResult]);

  return (
    <div className="bg-gray-50 rounded-lg p-6">
      <h3 className="text-xl font-semibold mb-4">五线谱</h3>
      <div className="overflow-x-auto">
        <div id="sheet-music" ref={containerRef}></div>
      </div>
      {transcriptionResult?.data?.notes_detected && (
        <div className="mt-4 text-sm text-gray-600">
          检测到 {transcriptionResult.data.notes_detected} 个音符
        </div>
      )}
    </div>
  );
}

export default SheetMusic;