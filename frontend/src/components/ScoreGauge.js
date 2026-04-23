/*
  ScoreGauge.js — Premium SVG circular gauge
*/
import React from "react";

function ScoreGauge({ score, color }) {
  const radius = 64;
  const circumference = 2 * Math.PI * radius;
  const clampedScore = Math.max(0, Math.min(100, score));
  const offset = circumference - (clampedScore / 100) * circumference;

  return (
    <svg
      viewBox="0 0 160 160"
      xmlns="http://www.w3.org/2000/svg"
      style={{ width: "100%", height: "100%", filter: "drop-shadow(0 10px 20px rgba(0,0,0,0.2))" }}
    >
      <defs>
        <linearGradient id="scoreGradient" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor={color} />
          <stop offset="100%" stopColor={color} stopOpacity="0.6" />
        </linearGradient>
      </defs>
      
      {/* Background circle */}
      <circle
        cx="80" cy="80" r={radius}
        fill="none"
        stroke="rgba(255,255,255,0.05)"
        strokeWidth="12"
      />

      {/* Foreground arc */}
      <circle
        cx="80" cy="80" r={radius}
        fill="none"
        stroke="url(#scoreGradient)"
        strokeWidth="12"
        strokeLinecap="round"
        strokeDasharray={circumference}
        strokeDashoffset={offset}
        transform="rotate(-90 80 80)"
        style={{
          transition: "stroke-dashoffset 1.5s cubic-bezier(0.16, 1, 0.3, 1)",
          filter: `drop-shadow(0 0 12px ${color}40)`,
        }}
      />

      {/* Score text */}
      <text
        x="80" y="80"
        textAnchor="middle"
        dominantBaseline="middle"
        fill="white"
        fontSize="36"
        fontFamily="var(--font-main)"
        fontWeight="800"
      >
        {clampedScore}
      </text>
      
      <text
        x="80" y="105"
        textAnchor="middle"
        fill="var(--text-muted)"
        fontSize="10"
        fontFamily="var(--font-mono)"
        fontWeight="500"
      >
        TOTAL SCORE
      </text>
    </svg>
  );
}

export default ScoreGauge;

