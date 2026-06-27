import React, { useState } from "react";
import Recorder from "./components/Recorder";
import FileUpload from "./components/FileUpload";
import EmotionResult from "./components/EmotionResult";
import "./App.css";

const API_URL = "http://localhost:8000";

export default function App() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState("mic");

  const analyze = async (file) => {
    setLoading(true);
    setError(null);
    setResult(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch(`${API_URL}/predict`, {
        method: "POST",
        body: formData,
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Server error");
      }
      const data = await res.json();
      setResult(data);
    } catch (err) {
      setError(err.message || "Could not reach the backend. Is it running?");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="header">
        <div className="header-inner">
          <div className="logo">
            <span className="logo-icon">🎙️</span>
            <span className="logo-text">EmoVoice</span>
          </div>
          <div className="sdg-badge">
            <span className="sdg-dot" />
            SDG 3 · Good Health &amp; Well-being
          </div>
        </div>
      </header>

      <main className="main">
        <section className="hero">
          <h1 className="hero-title">
            What is your voice<br />
            <span className="hero-accent">telling you?</span>
          </h1>
          <p className="hero-sub">
            Real-time emotional state detection from voice — built to support mental health awareness.
          </p>
        </section>

        <div className="card">
          <div className="tabs">
            <button
              className={`tab ${activeTab === "mic" ? "active" : ""}`}
              onClick={() => setActiveTab("mic")}
            >
              🎙️ Record
            </button>
            <button
              className={`tab ${activeTab === "upload" ? "active" : ""}`}
              onClick={() => setActiveTab("upload")}
            >
              📁 Upload
            </button>
          </div>

          <div className="tab-content">
            {activeTab === "mic" ? (
              <Recorder onAudioReady={analyze} disabled={loading} />
            ) : (
              <FileUpload onFileReady={analyze} disabled={loading} />
            )}
          </div>

          {loading && (
            <div className="loading">
              <div className="spinner" />
              <p>Analyzing emotional patterns...</p>
            </div>
          )}

          {error && (
            <div className="error-box">
              ⚠️ {error}
            </div>
          )}
        </div>

        {result && <EmotionResult result={result} />}

        <section className="how-it-works">
          <h3>How it works</h3>
          <div className="steps">
            <div className="step">
              <span className="step-icon">🎙️</span>
              <p>Record or upload your voice</p>
            </div>
            <div className="step-arrow">→</div>
            <div className="step">
              <span className="step-icon">📊</span>
              <p>MFCC features extracted</p>
            </div>
            <div className="step-arrow">→</div>
            <div className="step">
              <span className="step-icon">🧠</span>
              <p>ML model classifies emotion</p>
            </div>
            <div className="step-arrow">→</div>
            <div className="step">
              <span className="step-icon">💡</span>
              <p>Results with confidence score</p>
            </div>
          </div>
        </section>
      </main>

      <footer className="footer">
        <p>Built for Proto-thon 1.0 · RIT · SDG 3: Good Health &amp; Well-being</p>
      </footer>
    </div>
  );
}
