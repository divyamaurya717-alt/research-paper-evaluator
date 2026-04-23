/*
  ScoreBar.js — Animated progress bar for score breakdown
*/
import React from "react";
import "./ScoreBar.css";

function ScoreBar({ label, value, max, detail, color }) {
  const percent = Math.min(100, (value / max) * 100);

  return (
    <div className="score-bar-item">
      <div className="score-bar-header">
        <span className="score-bar-label">{label}</span>
        <span className="score-bar-value mono" style={{ color }}>
          {value} <span style={{ color: "var(--text-muted)" }}>/ {max}</span>
        </span>
      </div>
      <div className="score-bar-track">
        <div
          className="score-bar-fill"
          style={{
            width: `${percent}%`,
            background: color,
            boxShadow: `0 0 10px ${color}60`,
          }}
        />
      </div>
      {detail && <p className="score-bar-detail mono">{detail}</p>}
    </div>
  );
}

export default ScoreBar;
