import { useState, useEffect } from "react";

export default function LoadingScreen() {
  const [messageIndex, setMessageIndex] = useState(0);
  
  const messages = [
    "Analyzing repository structure...",
    "Scanning documentation...",
    "Identifying core tech stack...",
    "Mapping execution flow...",
    "Detecting architectural patterns...",
    "Reading code samples...",
    "Generating personalized insights..."
  ];

  useEffect(() => {
    const interval = setInterval(() => {
      setMessageIndex((prev) => (prev + 1) % messages.length);
    }, 2500);
    return () => clearInterval(interval);
  }, [messages.length]);

  return (
    <div className="loading-container">
      <div className="loading-content">
        <div className="main-spinner">
          <div className="inner-spin"></div>
          <div className="orbit-dot"></div>
        </div>
        
        <h2 className="loading-title">CodeCompass AI is thinking</h2>
        <div className="message-wrapper">
          <p className="loading-message" key={messageIndex}>
            {messages[messageIndex]}
          </p>
        </div>
      </div>

      <style dangerouslySetInnerHTML={{ __html: `
        .loading-container {
          height: 100vh;
          width: 100vw;
          display: flex;
          justify-content: center;
          align-items: center;
          background: #0f172a;
          color: white;
        }
        .loading-content {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 32px;
          max-width: 400px;
          text-align: center;
        }
        .main-spinner {
          position: relative;
          width: 80px;
          height: 80px;
        }
        .inner-spin {
          position: absolute;
          width: 100%;
          height: 100%;
          border: 4px solid rgba(99, 102, 241, 0.1);
          border-top-color: #6366f1;
          border-radius: 50%;
          animation: spin 1s linear infinite;
        }
        .orbit-dot {
          position: absolute;
          top: 0;
          left: 50%;
          width: 12px;
          height: 12px;
          background: #818cf8;
          border-radius: 50%;
          transform: translateX(-50%);
          box-shadow: 0 0 15px #6366f1;
        }
        .loading-title {
          font-size: 24px;
          font-weight: 700;
          letter-spacing: -0.02em;
        }
        .message-wrapper {
          height: 24px;
          overflow: hidden;
        }
        .loading-message {
          font-size: 16px;
          color: #94a3b8;
          animation: slideUp 0.5s ease-out;
        }

        @keyframes slideUp {
          from { transform: translateY(20px); opacity: 0; }
          to { transform: translateY(0); opacity: 1; }
        }
        @keyframes spin {
          to { transform: rotate(360deg); }
        }
      `}} />
    </div>
  );
}
