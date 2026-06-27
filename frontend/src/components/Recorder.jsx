import React, { useState, useRef, useEffect } from "react";

export default function Recorder({ onAudioReady, disabled }) {
  const [recording, setRecording] = useState(false);
  const [seconds, setSeconds] = useState(0);
  const [permissionDenied, setPermissionDenied] = useState(false);
  const mediaRecorderRef = useRef(null);
  const chunksRef = useRef([]);
  const timerRef = useRef(null);

  useEffect(() => {
    return () => clearInterval(timerRef.current);
  }, []);

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      chunksRef.current = [];
      const mediaRecorder = new MediaRecorder(stream, { mimeType: "audio/webm" });
      mediaRecorderRef.current = mediaRecorder;

      mediaRecorder.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data);
      };

      mediaRecorder.onstop = () => {
        const blob = new Blob(chunksRef.current, { type: "audio/webm" });
        const file = new File([blob], "recording.webm", { type: "audio/webm" });
        stream.getTracks().forEach((t) => t.stop());
        onAudioReady(file);
      };

      mediaRecorder.start();
      setRecording(true);
      setSeconds(0);
      timerRef.current = setInterval(() => setSeconds((s) => s + 1), 1000);
    } catch (err) {
      setPermissionDenied(true);
    }
  };

  const stopRecording = () => {
    mediaRecorderRef.current?.stop();
    setRecording(false);
    clearInterval(timerRef.current);
  };

  if (permissionDenied) {
    return (
      <div className="permission-error">
        🎙️ Microphone access denied. Allow it in browser settings and reload.
      </div>
    );
  }

  return (
    <div className="recorder">
      <button
        className={`record-btn ${recording ? "recording" : ""}`}
        onClick={recording ? stopRecording : startRecording}
        disabled={disabled}
      >
        <span className="record-icon">{recording ? "⏹" : "🎙️"}</span>
        <span>{recording ? `Stop  ${seconds}s` : "Record Voice"}</span>
      </button>
      {recording && (
        <div className="pulse-ring" />
      )}
      <p className="hint">
        {recording ? "Speak naturally — stop when done" : "Tap to start recording (3–10 seconds works best)"}
      </p>
    </div>
  );
}
