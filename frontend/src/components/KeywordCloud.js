/*
  KeywordCloud.js — Displays keywords as styled tags
  with varying sizes based on rank
*/
import React from "react";
import "./KeywordCloud.css";

function KeywordCloud({ keywords }) {
  if (!keywords || keywords.length === 0) {
    return <p style={{ color: "var(--text-muted)", fontSize: "0.9rem" }}>No keywords extracted.</p>;
  }

  return (
    <div className="keyword-cloud">
      {keywords.map((kw, idx) => {
        // First few keywords get larger size (they're highest ranked)
        const sizeClass = idx < 3 ? "kw-lg" : idx < 6 ? "kw-md" : "kw-sm";
        return (
          <span key={kw} className={`keyword-tag ${sizeClass}`}>
            {kw}
          </span>
        );
      })}
    </div>
  );
}

export default KeywordCloud;
