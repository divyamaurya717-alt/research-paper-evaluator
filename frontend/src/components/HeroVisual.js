import React from "react";
import "./HeroVisual.css";

const HeroVisual = () => {
  return (
    <div className="hero-visual">
      <div className="floating-paper">
        <div className="paper-side front">
          <div className="paper-line"></div>
          <div className="paper-line short"></div>
          <div className="paper-line"></div>
          <div className="paper-line"></div>
          <div className="paper-line short"></div>
          <div className="paper-dot"></div>
        </div>
        <div className="paper-side back"></div>
        <div className="paper-side top"></div>
        <div className="paper-side bottom"></div>
        <div className="paper-side left"></div>
        <div className="paper-side right"></div>
        
        {/* Glowing nodes around it */}
        <div className="node n1"></div>
        <div className="node n2"></div>
        <div className="node n3"></div>
      </div>
      
      {/* Background glow */}
      <div className="visual-glow"></div>
    </div>
  );
};

export default HeroVisual;
