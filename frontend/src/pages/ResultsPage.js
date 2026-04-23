/*
=====================================================
  ResultsPage.js — Analysis Results Dashboard
=====================================================
*/
import React from "react";
import { motion } from "framer-motion";
import ScoreGauge from "../components/ScoreGauge";
import ScoreBar from "../components/ScoreBar";
import KeywordCloud from "../components/KeywordCloud";
import "./ResultsPage.css";

function ResultsPage({ result, onReset }) {
  const { title, pages, summary, keywords, readability,
          content, citations, final_score } = result;

  const classColor = {
    "Good Paper":    "#4ade80",
    "Average Paper": "#fb923c",
    "Poor Paper":    "#f87171",
  }[final_score.classification] || "var(--text-secondary)";

  const container = {
    hidden: { opacity: 0 },
    show: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1
      }
    }
  };

  const item = {
    hidden: { opacity: 0, y: 20 },
    show: { opacity: 1, y: 0 }
  };

  return (
    <motion.div 
      className="results-page"
      variants={container}
      initial="hidden"
      animate="show"
    >
      {/* ── Top bar ── */}
      <div className="results-topbar">
        <button className="btn btn-ghost" onClick={onReset}>← New Analysis</button>
        <div className="mono" style={{ color: "var(--text-muted)", fontSize: "0.78rem" }}>
          {pages} pages analyzed
        </div>
      </div>

      {/* ── Title & Classification ── */}
      <motion.div className="results-hero glass" variants={item}>
        <div className="hero-top-row">
          <div className="classification-badge" style={{ borderColor: classColor, color: classColor }}>
            {final_score.badge} {final_score.classification}
          </div>
          
          {/* Originality Index Display */}
          <div className="originality-tag glass mono">
            <span style={{ color: "var(--text-muted)", marginRight: "0.5rem" }}>ORIGINALITY:</span>
            <span style={{ color: result.originality?.score > 50 ? "#4ade80" : "#f87171" }}>
              {result.originality?.score}% — {result.originality?.status}
            </span>
          </div>
        </div>
        
        <h2 className="paper-title">{title}</h2>
        <p className="result-message" style={{ color: classColor }}>
          {final_score.message}
        </p>
      </motion.div>


      {/* ── Score Gauge + Breakdown ── */}
      <div className="score-section">
        <motion.div className="card score-card glass" variants={item}>
          <div className="score-gauge-wrap">
            <ScoreGauge score={final_score.total_score} color={classColor} />
          </div>
          <div className="score-label-big">
            <span className="mono" style={{ color: "var(--text-muted)", fontSize: "0.8rem" }}>
              FINAL QUALITY SCORE
            </span>
            <div className="score-number" style={{ color: classColor }}>
              {final_score.total_score}<span>/100</span>
            </div>
          </div>
        </motion.div>

        <motion.div className="card breakdown-card glass" variants={item}>
          <h3>Analysis Matrix</h3>
          <div className="mono score-formula">
            Quality = (Readability × 0.2) + (Citations × 0.4) + (Content × 0.4)
          </div>
          <div className="divider" />

          <ScoreBar
            label="Linguistic Complexity"
            value={final_score.score_breakdown.readability_contribution}
            max={20}
            detail={`Flesch: ${readability.flesch_score} — ${readability.level}`}
            color="var(--accent-3)"
          />
          <ScoreBar
            label="Academic Authority"
            value={final_score.score_breakdown.citation_contribution}
            max={40}
            detail={citations.found ? `${citations.citation_count} global citations` : citations.note}
            color="var(--accent)"
          />
          <ScoreBar
            label="Structural Integrity"
            value={final_score.score_breakdown.content_contribution}
            max={40}
            detail={`${readability.word_count} tokens · ${content.sub_scores.sections} sections`}
            color="var(--accent-2)"
          />

          <div className="divider" />
          <div className="score-total-row">
            <span>Aggregated Score</span>
            <strong style={{ color: classColor }}>{final_score.total_score} / 100</strong>
          </div>
        </motion.div>
      </div>

      {/* ── Two-column grid ── */}
      <div className="two-col-grid">
        <motion.div className="card glass" variants={item}>
          <div className="card-header">
            <h3>📝 Executive Summary</h3>
            <span className="mono tag">AI-Extracted</span>
          </div>
          <p className="summary-text">{summary}</p>
        </motion.div>

        <motion.div className="card glass" variants={item}>
          <div className="card-header">
            <h3>🔑 Semantic Keywords</h3>
            <span className="mono tag">Neural Map</span>
          </div>
          <KeywordCloud keywords={keywords} />
        </motion.div>
      </div>

      {/* ── Readability ── */}
      <motion.div className="card glass" variants={item}>
        <div className="card-header">
          <h3>📖 Readability Insights</h3>
          <span className="mono tag">Linguistic Layer</span>
        </div>
        <div className="stats-grid">
          <StatBox label="Flesch Score" value={readability.flesch_score} unit="/100" />
          <StatBox label="Reading Level" value={readability.level} />
          <StatBox label="Word Count" value={readability.word_count.toLocaleString()} />
          <StatBox label="Sentence Count" value={readability.sentence_count.toLocaleString()} />
          <StatBox label="Avg Complexity" value={readability.avg_words_per_sentence} />
          <StatBox label="Normalized" value={readability.normalized_score} unit="/10" />
        </div>
      </motion.div>

      {/* ── Content ── */}
      <motion.div className="card glass" variants={item}>
        <div className="card-header">
          <h3>🧠 Content Intelligence</h3>
          <span className="mono tag">Structural Layer</span>
        </div>
        <div className="stats-grid">
          <StatBox label="Integrity Score" value={content.content_score} unit="/10" highlight />
          <StatBox label="Volume" value={content.sub_scores.length} unit="/10" />
          <StatBox label="Sectioning" value={content.sub_scores.sections} unit="/10" />
          <StatBox label="Objectivity" value={content.sub_scores.neutrality} unit="/10" />
          <StatBox label="Lexical Depth" value={content.sub_scores.vocabulary} unit="/10" />
          <StatBox label="Unique Tokens" value={content.breakdown.unique_words?.toLocaleString()} />
        </div>
        {content.breakdown.sections_found?.length > 0 && (
          <div className="sections-found">
            <span className="mono" style={{ color: "var(--text-muted)", fontSize: "0.75rem" }}>ARCHITECTURE DETECTED:</span>
            <div className="tags-row">
              {content.breakdown.sections_found.map(s => (
                <span key={s} className="tag" style={{ color: "var(--accent-3)", borderColor: "rgba(59, 130, 246, 0.3)" }}>{s}</span>
              ))}
            </div>
          </div>
        )}
      </motion.div>

      {/* ── Style ── */}
      <motion.div className="card glass" variants={item}>
        <div className="card-header">
          <h3>✍️ Linguistic Style</h3>
          <span className="mono tag">Syntax Analysis</span>
        </div>
        <div className="stats-grid">
          <StatBox label="Academic Tone" value={result.style?.academic_tone || 0} unit="/10" highlight />
          <StatBox label="Sentence Variety" value={result.style?.sentence_variety || 0} unit="/10" />
          <StatBox label="Avg Sent. Length" value={result.style?.avg_sentence_length || 0} unit=" words" />
          <StatBox label="Style Note" value={result.style?.style_notes || "N/A"} />
        </div>
      </motion.div>

      {/* ── Citation ── */}
      <motion.div className="card glass" variants={item}>
        <div className="card-header">
          <h3>📚 Authority Verification</h3>
          <span className="mono tag">Global Index</span>
        </div>
        {citations.found ? (
          <div className="citation-found">
            <div className="citation-count-display glass">
              <span className="citation-number">{citations.citation_count}</span>
              <div style={{ display: "flex", flexDirection: "column" }}>
                <span className="mono" style={{ color: "var(--text-primary)", fontWeight: "600" }}>GLOBAL CITATIONS</span>
                <span className="mono" style={{ color: "var(--text-secondary)", fontSize: "0.7rem" }}>Indexed via Semantic Scholar</span>
              </div>
            </div>
            <div className="divider" />
            <div className="stats-grid">
              <StatBox label="Pub Year" value={citations.year || "N/A"} />
              <StatBox label="Authority Score" value={`${citations.citation_score}/10`} />
            </div>
          </div>
        ) : (
          <div className="summary-text" style={{ border: "1px dashed var(--glass-border)", opacity: 0.7 }}>
            ⚠️ {citations.note || "Authority mapping unavailable."}
          </div>
        )}
      </motion.div>

      <motion.div className="results-footer" variants={item}>
        <button className="btn btn-primary" onClick={onReset}>← Analyze Another Document</button>
        <p className="mono" style={{ color: "var(--text-muted)", fontSize: "0.75rem", marginTop: "1rem" }}>Neural Processing Pipeline · v2.0.4</p>
      </motion.div>
    </motion.div>
  );
}

function StatBox({ label, value, unit = "", highlight = false }) {
  return (
    <div className={`stat-box ${highlight ? "stat-highlight" : ""}`}>
      <span className="stat-label mono">{label}</span>
      <span className="stat-value" style={highlight ? { color: "var(--accent)" } : {}}>{value}{unit}</span>
    </div>
  );
}

export default ResultsPage;
