import React from "react";

const EMOTION_COLORS = {
  neutral:   "#94a3b8",
  calm:      "#67e8f9",
  happy:     "#fbbf24",
  sad:       "#60a5fa",
  angry:     "#f87171",
  fearful:   "#c084fc",
  disgust:   "#4ade80",
  surprised: "#fb923c",
};

export default function EmotionResult({ result }) {
  if (!result) return null;

  const { emotion, emoji, confidence, all_scores, processing_time_ms } = result;

  const chartData = Object.entries(all_scores)
    .map(([label, score]) => ({ label, score: Math.round(score * 100) }))
    .sort((a, b) => b.score - a.score);

  const maxScore = Math.max(...chartData.map(d => d.score));

  return (
    <div className="result-card">
      <div className="emotion-hero">
        <span className="emotion-emoji">{emoji}</span>
        <div className="emotion-info">
          <h2 className="emotion-label">{emotion.toUpperCase()}</h2>
          <div className="confidence-row">
            <div className="confidence-bar-track">
              <div
                className="confidence-bar-fill"
                style={{
                  width: `${Math.round(confidence * 100)}%`,
                  background: EMOTION_COLORS[emotion] || "#a78bfa",
                }}
              />
            </div>
            <span className="confidence-pct">{Math.round(confidence * 100)}%</span>
          </div>
        </div>
      </div>

      <div className="chart-section">
        <p className="chart-title">All Emotion Scores</p>
        <div className="bar-chart">
          {chartData.map(({ label, score }) => (
            <div key={label} className="bar-row">
              <span className="bar-label">{label}</span>
              <div className="bar-track">
                <div
                  className="bar-fill"
                  style={{
                    width: `${maxScore > 0 ? (score / maxScore) * 100 : 0}%`,
                    background: EMOTION_COLORS[label] || "#a78bfa",
                  }}
                />
              </div>
              <span className="bar-pct">{score}%</span>
            </div>
          ))}
        </div>
      </div>

      <p className="processing-time">Analyzed in {processing_time_ms}ms</p>
    </div>
  );
}
