// API服务
const API_URL = 'http://localhost:8000/api';

export const uploadAudioFile = async (file) => {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_URL}/upload`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || 'Upload failed');
  }

  return response.json();
};

export const generateMusicXml = async (midiData) => {
  const response = await fetch(`${API_URL}/generate-musicxml`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(midiData),
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || 'MusicXML generation failed');
  }

  return response.json();
};
