import React, { useRef, useState } from "react";

const ACCEPTED = [".wav", ".mp3", ".ogg", ".webm", ".m4a"];

export default function FileUpload({ onFileReady, disabled }) {
  const inputRef = useRef(null);
  const [dragOver, setDragOver] = useState(false);
  const [fileName, setFileName] = useState(null);

  const handleFile = (file) => {
    if (!file) return;
    const ext = "." + file.name.split(".").pop().toLowerCase();
    if (!ACCEPTED.includes(ext)) {
      alert(`Unsupported format. Use: ${ACCEPTED.join(", ")}`);
      return;
    }
    setFileName(file.name);
    onFileReady(file);
  };

  const onDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    handleFile(e.dataTransfer.files[0]);
  };

  return (
    <div
      className={`dropzone ${dragOver ? "drag-over" : ""} ${disabled ? "disabled" : ""}`}
      onClick={() => !disabled && inputRef.current.click()}
      onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
      onDragLeave={() => setDragOver(false)}
      onDrop={onDrop}
    >
      <input
        ref={inputRef}
        type="file"
        accept={ACCEPTED.join(",")}
        style={{ display: "none" }}
        onChange={(e) => handleFile(e.target.files[0])}
      />
      <span className="upload-icon">📁</span>
      <p className="upload-label">
        {fileName ? `✓ ${fileName}` : "Drop audio file or click to browse"}
      </p>
      <p className="upload-hint">{ACCEPTED.join("  ·  ")}</p>
    </div>
  );
}
