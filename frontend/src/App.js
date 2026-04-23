/*
=====================================================
  App.js — Root Component
  Research Paper Quality Evaluation System
=====================================================
*/
import React, { useState } from "react";
import UploadPage from "./pages/UploadPage";
import ResultsPage from "./pages/ResultsPage";
import HistoryPage from "./pages/HistoryPage";
import "./App.css";

function App() {
  const [view, setView] = useState("upload"); // upload, results, history
  const [analysisResult, setAnalysisResult] = useState(null);

  const handleAnalysisComplete = (data) => {
    setAnalysisResult(data);
    setView("results");
  };

  const handleReset = () => {
    setAnalysisResult(null);
    setView("upload");
  };

  const handleViewResult = (result) => {
    setAnalysisResult(result);
    setView("results");
  };

  return (
    <div className="app-container">
      {/* Background elements */}
      <div className="mesh-gradient"></div>
      <div className="blob blob-1"></div>
      <div className="blob blob-2"></div>

      {/* Navigation Bar */}
      <nav className="main-nav glass">
        <div className="nav-logo mono" onClick={handleReset}>RESEARCH.AI</div>
        <div className="nav-links">
          <button 
            className={`nav-btn ${view === "upload" ? "active" : ""}`}
            onClick={() => setView("upload")}
          >
            Analyzer
          </button>
          <button 
            className={`nav-btn ${view === "history" ? "active" : ""}`}
            onClick={() => setView("history")}
          >
            Archive
          </button>
        </div>
      </nav>

      <main className="main-content">
        {view === "upload" && (
          <UploadPage onComplete={handleAnalysisComplete} />
        )}
        
        {view === "results" && analysisResult && (
          <ResultsPage result={analysisResult} onReset={handleReset} />
        )}

        {view === "history" && (
          <HistoryPage onViewResult={handleViewResult} />
        )}
      </main>

      <footer className="main-footer mono">
        &copy; {new Date().getFullYear()} Automated Quality Evaluator · Version 2.1.0
      </footer>
    </div>
  );
}

export default App;
