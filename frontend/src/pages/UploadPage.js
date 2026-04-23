/*
=====================================================
  UploadPage.js — PDF Upload Interface
=====================================================
*/
import React, { useState, useRef } from "react";
import axios from "axios";
import { motion, AnimatePresence } from "framer-motion";
import HeroVisual from "../components/HeroVisual";
import "./UploadPage.css";

function UploadPage({ onComplete }) {
  const [file, setFile] = useState(null);           // Selected PDF file
  const [isDragging, setIsDragging] = useState(false); // Drag-over state
  const [loading, setLoading] = useState(false);    // API call in progress
  const [progress, setProgress] = useState("");     // Loading message
  const [error, setError] = useState("");           // Error message
  const fileInputRef = useRef(null);

  // ── File selection handlers ──────────────────────
  const handleFileSelect = (selectedFile) => {
    if (selectedFile && selectedFile.type === "application/pdf") {
      setFile(selectedFile);
      setError("");
    } else {
      setError("Please select a valid PDF file.");
    }
  };

  const handleInputChange = (e) => {
    handleFileSelect(e.target.files[0]);
  };

  // ── Drag-and-drop handlers ───────────────────────
  const handleDragOver  = (e) => { e.preventDefault(); setIsDragging(true); };
  const handleDragLeave = ()  => setIsDragging(false);
  const handleDrop      = (e) => {
    e.preventDefault();
    setIsDragging(false);
    handleFileSelect(e.dataTransfer.files[0]);
  };

  // ── Submit for analysis ──────────────────────────
  const handleAnalyze = async () => {
    if (!file) return;
    setLoading(true);
    setError("");

    // Animated progress messages
    const messages = [
      "📄 Extracting text layers...",
      "🔤 Preprocessing linguistics...",
      "🔑 Extracting semantic keywords...",
      "📊 Calculating academic readability...",
      "🌐 Querying Semantic Scholar database...",
      "🧠 Scoring content structure...",
      "✨ Finalizing quality assessment...",
    ];
    let idx = 0;
    setProgress(messages[0]);
    const interval = setInterval(() => {
      idx = (idx + 1) % messages.length;
      setProgress(messages[idx]);
    }, 1400);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await axios.post("/analyze", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });

      clearInterval(interval);
      onComplete(response.data);

    } catch (err) {
      clearInterval(interval);
      setError(
        err.response?.data?.error ||
        "Analysis failed. Ensure the AI Backend is operational."
      );
    } finally {
      setLoading(false);
      setProgress("");
    }
  };

  const formatSize = (bytes) => {
    if (bytes < 1024)       return `${bytes} B`;
    if (bytes < 1024*1024)  return `${(bytes/1024).toFixed(1)} KB`;
    return `${(bytes/1024/1024).toFixed(1)} MB`;
  };

  return (
    <motion.div 
      className="upload-page"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.8 }}
    >
      {/* ── 3D Visual Section ── */}
      <HeroVisual />

      {/* ── Header ── */}
      <header className="upload-header">
        <motion.div 
          className="header-badge mono"
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.3 }}
        >
          Next-Gen · Research AI
        </motion.div>
        <h1>Intelligence-Driven<br /><em>Quality Evaluator</em></h1>
        <p className="header-subtitle">
          Experience the future of academic analysis. Our neural pipeline evaluates 
          complexity, citations, and structural integrity in seconds.
        </p>
      </header>

      {/* ── Feature Pills ── */}
      <div className="feature-pills">
        {["Neural Extraction", "Linguistic Scoring", "Semantic Keyword Map",
          "Global Citation Index", "Integrity Check"].map((f, i) => (
          <motion.span 
            key={f} 
            className="feature-pill"
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.5 + i * 0.1 }}
          >
            {f}
          </motion.span>
        ))}
      </div>

      {/* ── Upload Card ── */}
      <motion.div 
        className="upload-card card glass"
        whileHover={{ scale: 1.01 }}
        transition={{ duration: 0.3 }}
      >
        <div
          className={`drop-zone ${isDragging ? "dragging" : ""} ${file ? "has-file" : ""}`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={() => !file && fileInputRef.current.click()}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf"
            onChange={handleInputChange}
            style={{ display: "none" }}
          />

          <AnimatePresence mode="wait">
            {!file ? (
              <motion.div 
                key="empty"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
              >
                <div className="drop-icon">🛡️</div>
                <p className="drop-title">Secure PDF Upload</p>
                <p className="drop-subtitle">Drag paper here or click to browse</p>
                <span className="drop-hint mono">ISO Standard Analysis · Max 20MB</span>
              </motion.div>
            ) : (
              <motion.div 
                key="file"
                className="file-preview"
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
              >
                <div className="file-icon">📜</div>
                <div className="file-info">
                  <p className="file-name">{file.name}</p>
                  <p className="file-size mono">{formatSize(file.size)} · Indexed Paper</p>
                </div>
                <button
                  className="remove-file"
                  onClick={(e) => { e.stopPropagation(); setFile(null); }}
                >✕</button>
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {error && <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="error-box">⚠️ {error}</motion.div>}

        {loading && (
          <div className="loading-box glass">
            <div className="spinner" />
            <span className="mono">{progress}</span>
          </div>
        )}

        <button
          className="btn btn-primary analyze-btn"
          onClick={handleAnalyze}
          disabled={!file || loading}
        >
          {loading ? "Neural Processing..." : "Initiate Analysis →"}
        </button>
      </motion.div>

      {/* ── How it works ── */}
      <div className="how-it-works">
        <h3>Analysis Architecture</h3>
        <div className="steps">
          {[
            { n: "01", title: "Ingestion", desc: "Multi-threaded text extraction" },
            { n: "02", title: "NLP Flow", desc: "Deep linguistic pattern recognition" },
            { n: "03", title: "API Sync",  desc: "Real-time Semantic Scholar verification" },
            { n: "04", title: "Synthesis",   desc: "Weighted algorithmic quality scoring" },
          ].map((step, i) => (
            <motion.div 
              key={step.n} 
              className="step-item glass"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.8 + i * 0.1 }}
            >
              <span className="step-num mono">{step.n}</span>
              <strong>{step.title}</strong>
              <p>{step.desc}</p>
            </motion.div>
          ))}
        </div>
      </div>
    </motion.div>
  );
}

export default UploadPage;

