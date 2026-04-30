import { useState } from "react";

export default function LandingPage({ onAnalyze }) {
  const [repo, setRepo] = useState("");
  const [level, setLevel] = useState("Beginner");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleAnalyze = async () => {
    if (!repo) {
      alert("Please paste a GitHub repository URL");
      return;
    }
    setIsSubmitting(true);
    await onAnalyze(repo, level);
    setIsSubmitting(false);
  };

  const levels = ["Beginner", "Intermediate", "Advanced"];

  return (
    <div className="landing-container">
      <div className="hero-section animate-fade-in">
        <h1 className="hero-title">Understand Any Codebase in Seconds</h1>
        <p className="hero-subtitle">AI-powered onboarding for developers</p>
      </div>

      <div className="input-card glass-card animate-fade-in">
        <div className="input-group">
          <div className="input-icon">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.38 13.38 0 0 0-7 0C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 9 18.13V22"></path>
            </svg>
          </div>
          <input
            type="text"
            className="main-input"
            placeholder="Paste GitHub repo URL..."
            value={repo}
            onChange={(e) => setRepo(e.target.value)}
            disabled={isSubmitting}
          />
        </div>

        <div className="level-toggle-container">
          <p className="toggle-label">Select Learning Depth:</p>
          <div className="level-toggle">
            {levels.map((lvl) => (
              <button
                key={lvl}
                className={`toggle-btn ${level === lvl ? "active" : ""}`}
                onClick={() => setLevel(lvl)}
                disabled={isSubmitting}
              >
                {lvl}
              </button>
            ))}
          </div>
        </div>

        <button 
          onClick={handleAnalyze} 
          className="btn-primary main-cta"
          disabled={isSubmitting}
        >
          {isSubmitting ? <div className="spinner"></div> : "Analyze Project"}
        </button>
      </div>

      <style dangerouslySetInnerHTML={{ __html: `
        .landing-container {
          height: 100vh;
          width: 100vw;
          display: flex;
          flex-direction: column;
          justify-content: center;
          align-items: center;
          padding: 20px;
          gap: 40px;
        }
        .hero-section {
          text-align: center;
        }
        .hero-title {
          font-size: clamp(32px, 5vw, 56px);
          font-weight: 800;
          background: linear-gradient(to right, #fff, #94a3b8);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
          margin-bottom: 12px;
        }
        .hero-subtitle {
          font-size: clamp(16px, 2vw, 20px);
          color: #94a3b8;
        }
        .input-card {
          width: 100%;
          max-width: 600px;
          padding: 40px;
          display: flex;
          flex-direction: column;
          gap: 30px;
        }
        .input-group {
          position: relative;
          display: flex;
          align-items: center;
        }
        .input-icon {
          position: absolute;
          left: 16px;
          color: #6366f1;
        }
        .main-input {
          width: 100%;
          padding: 16px 16px 16px 48px;
          border-radius: 12px;
          background: rgba(15, 23, 42, 0.6);
          border: 1px solid #334155;
          color: white;
          font-size: 16px;
          outline: none;
          transition: border-color 0.3s;
        }
        .main-input:focus {
          border-color: #6366f1;
          box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2);
        }
        .level-toggle-container {
          display: flex;
          flex-direction: column;
          gap: 12px;
        }
        .toggle-label {
          font-size: 14px;
          color: #94a3b8;
          font-weight: 500;
        }
        .level-toggle {
          display: flex;
          background: #0f172a;
          padding: 4px;
          border-radius: 10px;
          gap: 4px;
        }
        .toggle-btn {
          flex: 1;
          padding: 10px;
          border: none;
          border-radius: 8px;
          background: transparent;
          color: #94a3b8;
          cursor: pointer;
          font-weight: 600;
          transition: all 0.2s;
        }
        .toggle-btn.active {
          background: #1e293b;
          color: white;
          box-shadow: 0 2px 8px rgba(0,0,0,0.2);
        }
        .main-cta {
          width: 100%;
          font-size: 18px;
          height: 56px;
        }

        @media (max-width: 480px) {
          .input-card {
            padding: 24px;
          }
          .level-toggle {
            flex-direction: column;
          }
        }
      `}} />
    </div>
  );
}
