import React, { useState, useEffect } from "react";
import axios from "axios";
import { motion } from "framer-motion";
import "./HistoryPage.css";

function HistoryPage({ onViewResult }) {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    try {
      const response = await axios.get("/history");
      setHistory(response.data);
    } catch (err) {
      console.error("Failed to fetch history", err);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (e, id) => {
    e.stopPropagation();
    if (!window.confirm("Delete this result?")) return;
    try {
      await axios.delete(`/history/${id}`);
      setHistory(history.filter(item => item.id !== id));
    } catch (err) {
      alert("Failed to delete");
    }
  };

  const container = {
    hidden: { opacity: 0 },
    show: {
      opacity: 1,
      transition: { staggerChildren: 0.05 }
    }
  };

  const itemAnim = {
    hidden: { opacity: 0, x: -20 },
    show: { opacity: 1, x: 0 }
  };

  return (
    <motion.div 
      className="history-page"
      variants={container}
      initial="hidden"
      animate="show"
    >
      <header className="history-header">
        <h1>Analysis <em>Archive</em></h1>
        <p className="mono">Access past intelligence reports</p>
      </header>

      {loading ? (
        <div className="loading-state glass">
          <div className="spinner" />
          <p className="mono">Loading Archive...</p>
        </div>
      ) : history.length === 0 ? (
        <div className="empty-state glass">
          <p>No history found. Analyze some papers to see them here.</p>
        </div>
      ) : (
        <div className="history-list">
          {history.map((item) => (
            <motion.div 
              key={item.id} 
              className="history-item glass"
              variants={itemAnim}
              whileHover={{ scale: 1.02, x: 10 }}
              onClick={() => onViewResult(item.result)}
            >
              <div className="history-info">
                <span className="history-date mono">{new Date(item.timestamp).toLocaleDateString()}</span>
                <h3 className="history-title">{item.title}</h3>
                <p className="history-file mono">{item.filename}</p>
              </div>
              <div className="history-meta">
                <div 
                  className="history-score" 
                  style={{ color: item.score >= 70 ? "#4ade80" : item.score >= 40 ? "#fb923c" : "#f87171" }}
                >
                  {item.score}<span>/100</span>
                </div>
                <button 
                  className="delete-btn" 
                  onClick={(e) => handleDelete(e, item.id)}
                >✕</button>
              </div>
            </motion.div>
          ))}
        </div>
      )}
    </motion.div>
  );
}

export default HistoryPage;
