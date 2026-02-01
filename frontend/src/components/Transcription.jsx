import React, { useState, useRef } from 'react';
import { Mic, Square, Loader } from 'lucide-react';

export default function Transcription({ onTranscription }) {
  const [isRecording, setIsRecording] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorderRef.current = new MediaRecorder(stream, { mimeType: 'audio/webm' });
      audioChunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorderRef.current.onstop = sendAudio;
      mediaRecorderRef.current.start();
      setIsRecording(true);
    } catch (err) {
      console.error("Microphone access denied:", err);
      alert("Could not access microphone.");
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      setIsProcessing(true);
    }
  };

  const sendAudio = async () => {
    const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
    const formData = new FormData();
    formData.append("file", audioBlob, "recording.webm");

    try {
      const res = await fetch("/api/transcribe", {
        method: "POST",
        body: formData
      });
      const data = await res.json();
      if (data.text) {
        onTranscription(data.text);
      }
    } catch (err) {
      console.error("Transcription failed:", err);
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="transcription-control">
      {isProcessing ? (
        <button disabled className="mic-btn processing">
           <Loader className="animate-spin" size={18} />
        </button>
      ) : isRecording ? (
        <button onClick={stopRecording} className="mic-btn recording">
          <Square color="white" fill="white" size={16} />
        </button>
      ) : (
        <button onClick={startRecording} className="mic-btn">
          <Mic size={20} />
        </button>
      )}
    </div>
  );
}
