import { useState } from "react";
import Sidebar from "../components/Sidebar";
import Chatbot from "../components/Chatbot";

export default function Dashboard({ data, onBack }) {
  const [activeSection, setActiveSection] = useState("Summary");
  const [copiedId, setCopiedId] = useState(null);

  const handleCopy = (text, id) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  if (!data) return null;

  // Handle complex architecture object vs old formats
  let archNodes = [];
  let archFlow = [];
  
  if (data.architecture?.nodes) {
    archNodes = data.architecture.nodes;
    archFlow = data.architecture.flow || [];
  } else if (Array.isArray(data.architecture)) {
    archNodes = data.architecture;
  } else if (typeof data.architecture === 'string') {
    archNodes = data.architecture.split("→").map(n => ({ name: n.trim(), desc: "" }));
  }

  // Render the active content block
  const renderContent = () => {
    switch (activeSection) {
      case "Summary":
        return (
          <section className="glass-card active-view animate-fade-slide">
            <h2 className="section-title">Project Summary</h2>
            <p className="summary-text">{data.summary}</p>
            <div className="tech-stack-container">
              <h4 className="tech-label">Tech Stack</h4>
              <div className="tech-chips">
                {data.techStack?.map(tech => (
                  <span key={tech} className="tech-chip">{tech}</span>
                ))}
              </div>
            </div>
          </section>
        );
      case "Architecture":
        return (
          <section className="glass-card active-view animate-fade-slide">
            <h2 className="section-title">System Architecture</h2>
            <div className="architecture-flow-container">
              {archNodes.map((node, index) => (
                <div key={index} className="flow-step">
                  <div className="arch-node glass-card">
                    <span className="node-text">{node.name}</span>
                    {node.desc && <p className="node-desc">{node.desc}</p>}
                    {node.evidence && node.evidence.length > 0 && (
                      <div className="node-evidence">
                        <span className="evidence-label">Evidence:</span>
                        <div className="evidence-tags">
                          {node.evidence.map((file, idx) => (
                            <code key={idx} className="evidence-tag">{file}</code>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                  {index < archNodes.length - 1 && (
                    <div className="flow-arrow">
                      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#6366f1" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
                        <line x1="12" y1="5" x2="12" y2="19"></line>
                        <polyline points="19 12 12 19 5 12"></polyline>
                      </svg>
                    </div>
                  )}
                </div>
              ))}
            </div>
            {archFlow.length > 0 && (
              <div className="arch-flow-summary">
                <h4 className="tech-label">Logical Data Flow</h4>
                <div className="flow-sequence">
                  {archFlow.join("  ➜  ")}
                </div>
              </div>
            )}
          </section>
        );
      case "Where to Start":
        return (
          <section className="glass-card active-view animate-fade-slide">
            <h2 className="section-title">Where to Start</h2>
            <div className="points-list-expanded">
              {data.startPoints?.map((point, i) => (
                <div key={i} className="point-item-large">
                  <div className="point-header">
                    <span className="point-index">{i + 1}</span>
                    <code className="path-text-large">{point.path}</code>
                  </div>
                  <p className="desc-text-large">{point.desc}</p>
                </div>
              ))}
            </div>
          </section>
        );
      case "Setup Guide":
        return (
          <section className="glass-card active-view animate-fade-slide">
            <h2 className="section-title">Setup Guide</h2>
            <div className="setup-list-expanded">
              {data.setup?.map((item, i) => (
                <div key={i} className="setup-card">
                  <div className="setup-header">
                    <span className="step-badge">Step {item.step || i + 1}</span>
                    <h3 className="setup-step-title">{item.title}</h3>
                  </div>
                  {item.description && <p className="setup-desc">{item.description}</p>}
                  
                  {item.commands && item.commands.map((cmd, cmdIdx) => {
                    const uniqueId = `${i}-${cmdIdx}`;
                    return (
                      <div key={cmdIdx} className="cmd-wrapper">
                        <code className="setup-cmd-large">{cmd}</code>
                        <button 
                          className={`copy-btn ${copiedId === uniqueId ? 'copied' : ''}`}
                          onClick={() => handleCopy(cmd, uniqueId)}
                        >
                          {copiedId === uniqueId ? 'Copied!' : 'Copy'}
                        </button>
                      </div>
                    );
                  })}
                  
                  {/* Fallback for old cached data format */}
                  {item.cmd && !item.commands && (
                    <div className="cmd-wrapper">
                      <code className="setup-cmd-large">{item.cmd}</code>
                      <button 
                        className={`copy-btn ${copiedId === `old-${i}` ? 'copied' : ''}`}
                        onClick={() => handleCopy(item.cmd, `old-${i}`)}
                      >
                        {copiedId === `old-${i}` ? 'Copied!' : 'Copy'}
                      </button>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </section>
        );
      case "Learn":
        return (
          <section className="glass-card active-view animate-fade-slide">
            <h2 className="section-title">Learning Path</h2>
            <div className="learn-grid">
              {data.learn?.map((item, i) => (
                <a key={i} href={item.link} target="_blank" rel="noreferrer" className="learn-card-large">
                  <div className="learn-icon">📚</div>
                  <div className="learn-info">
                    <h4 className="learn-title">{item.title}</h4>
                    <p className="learn-url">{new URL(item.link).hostname}</p>
                  </div>
                  <div className="external-arrow">→</div>
                </a>
              ))}
            </div>
          </section>
        );
      default:
        return null;
    }
  };

  return (
    <div className="dashboard-root">
      <Sidebar activeSection={activeSection} setActiveSection={setActiveSection} />

      <main className="main-content-area">
        <header className="main-header">
          <div className="header-left">
            <button onClick={onBack} className="btn-back">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <line x1="19" y1="12" x2="5" y2="12"></line>
                <polyline points="12 19 5 12 12 5"></polyline>
              </svg>
              Home
            </button>
            <h2 className="header-project-name">{data.name}</h2>
          </div>
        </header>

        <div className="content-scroll-container">
          <div className="dashboard-focus-view" key={activeSection}>
            {renderContent()}
          </div>
        </div>
      </main>

      <div className="chat-panel-container">
        <Chatbot />
      </div>

      <style dangerouslySetInnerHTML={{ __html: `
        .dashboard-root {
          display: flex;
          width: 100vw;
          height: 100vh;
          background: #0f172a;
          color: white;
          overflow: hidden;
        }

        .main-content-area {
          flex: 1;
          display: flex;
          flex-direction: column;
          background: #111827;
          border-left: 1px solid #1f2937;
          border-right: 1px solid #1f2937;
        }

        .main-header {
          height: 64px;
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 0 32px;
          background: rgba(17, 24, 39, 0.8);
          backdrop-filter: blur(8px);
          border-bottom: 1px solid #1f2937;
        }

        .header-left {
          display: flex;
          align-items: center;
          gap: 20px;
        }

        .header-project-name {
          font-size: 18px;
          font-weight: 700;
          color: #f3f4f6;
        }

        .btn-back {
          background: transparent;
          border: 1px solid #374151;
          color: #94a3b8;
          padding: 6px 12px;
          border-radius: 8px;
          cursor: pointer;
          display: flex;
          align-items: center;
          gap: 8px;
          font-size: 13px;
          transition: all 0.3s;
        }

        .btn-back:hover {
          background: #1f2937;
          color: white;
          transform: scale(1.03);
        }

        .content-scroll-container {
          flex: 1;
          overflow-y: auto;
          padding: 40px;
          display: flex;
          justify-content: center;
        }

        .dashboard-focus-view {
          width: 100%;
          max-width: 900px;
        }

        .glass-card {
          background: rgba(255, 255, 255, 0.03);
          backdrop-filter: blur(12px);
          border: 1px solid rgba(255, 255, 255, 0.05);
          border-radius: 16px;
          padding: 40px;
        }

        /* Animations */
        .animate-fade-slide {
          animation: fadeSlide 0.3s cubic-bezier(0.4, 0, 0.2, 1) forwards;
        }

        @keyframes fadeSlide {
          from {
            opacity: 0;
            transform: translateY(10px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }

        .section-title {
          font-size: 32px;
          font-weight: 800;
          margin-bottom: 24px;
          background: linear-gradient(to right, #fff, #818cf8);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
        }

        /* Architecture Visual Flow */
        .architecture-flow-container {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 16px;
          padding: 20px 0;
        }
        .flow-step {
          display: flex;
          flex-direction: column;
          align-items: center;
          width: 100%;
          max-width: 400px;
        }
        .arch-node {
          width: 100%;
          padding: 20px !important;
          text-align: center;
          background: rgba(99, 102, 241, 0.05) !important;
          border: 1px solid rgba(99, 102, 241, 0.2) !important;
          box-shadow: 0 4px 15px rgba(0,0,0,0.2);
          transition: all 0.3s;
        }
        .arch-node:hover {
          transform: scale(1.03);
          background: rgba(99, 102, 241, 0.1) !important;
          border-color: rgba(99, 102, 241, 0.4) !important;
          box-shadow: 0 0 20px rgba(99, 102, 241, 0.2);
        }
        .node-desc {
          margin-top: 10px;
          font-size: 14px;
          color: #94a3b8;
          line-height: 1.5;
        }
        .node-evidence {
          margin-top: 16px;
          padding-top: 12px;
          border-top: 1px solid rgba(255,255,255,0.05);
          text-align: left;
        }
        .evidence-label {
          font-size: 11px;
          font-weight: 700;
          color: #6366f1;
          text-transform: uppercase;
          letter-spacing: 0.05em;
          display: block;
          margin-bottom: 6px;
        }
        .evidence-tags {
          display: flex;
          flex-wrap: wrap;
          gap: 6px;
        }
        .evidence-tag {
          font-size: 11px;
          color: #818cf8;
          background: rgba(129, 140, 248, 0.1);
          padding: 2px 6px;
          border-radius: 4px;
        }
        .arch-flow-summary {
          margin-top: 40px;
          padding: 24px;
          background: rgba(99, 102, 241, 0.05);
          border-radius: 12px;
          border: 1px solid rgba(99, 102, 241, 0.1);
        }
        .flow-sequence {
          font-family: 'JetBrains Mono', monospace;
          color: #a5b4fc;
          font-size: 14px;
          font-weight: 600;
        }
        .flow-arrow {
          margin: 8px 0;
          animation: bounceDown 2s infinite;
        }

        @keyframes bounceDown {
          0%, 20%, 50%, 80%, 100% {transform: translateY(0);}
          40% {transform: translateY(5px);}
          60% {transform: translateY(3px);}
        }

        .summary-text {
          font-size: 17px;
          line-height: 1.8;
          color: #cbd5e1;
        }

        .tech-stack-container {
          margin-top: 40px;
          padding-top: 32px;
          border-top: 1px solid rgba(255,255,255,0.05);
        }

        .tech-label {
          font-size: 14px;
          font-weight: 700;
          color: #6366f1;
          text-transform: uppercase;
          margin-bottom: 16px;
          letter-spacing: 0.1em;
        }

        .tech-chips {
          display: flex;
          gap: 12px;
          flex-wrap: wrap;
        }

        .tech-chip {
          padding: 8px 18px;
          background: rgba(99, 102, 241, 0.1);
          border: 1px solid rgba(99, 102, 241, 0.2);
          border-radius: 99px;
          font-size: 14px;
          font-weight: 600;
          color: #a5b4fc;
          transition: all 0.3s;
          cursor: default;
        }

        .tech-chip:hover {
          transform: scale(1.05);
          background: #6366f1;
          color: white;
          box-shadow: 0 0 20px rgba(99, 102, 241, 0.3);
        }

        /* Where to Start */
        .point-item-large {
          background: rgba(15, 23, 42, 0.4);
          padding: 24px;
          border-radius: 16px;
          margin-bottom: 20px;
          border: 1px solid transparent;
          transition: all 0.3s;
        }
        .point-item-large:hover {
          border-color: rgba(99, 102, 241, 0.3);
          transform: scale(1.02);
        }
        .point-header {
          display: flex;
          align-items: center;
          gap: 16px;
          margin-bottom: 12px;
        }
        .point-index {
          width: 28px;
          height: 28px;
          background: #6366f1;
          color: white;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 14px;
          font-weight: 700;
        }
        .path-text-large {
          color: #818cf8;
          font-size: 16px;
          font-weight: 700;
        }
        .desc-text-large {
          color: #94a3b8;
          font-size: 15px;
          padding-left: 44px;
        }

        /* Setup Guide */
        .setup-card {
          margin-bottom: 32px;
          background: rgba(15, 23, 42, 0.4);
          padding: 24px;
          border-radius: 16px;
        }
        .setup-header {
          display: flex;
          align-items: center;
          gap: 12px;
          margin-bottom: 8px;
        }
        .step-badge {
          background: #6366f1;
          color: white;
          padding: 4px 10px;
          border-radius: 6px;
          font-size: 12px;
          font-weight: 700;
          text-transform: uppercase;
        }
        .setup-step-title {
          font-size: 18px;
          color: #f3f4f6;
        }
        .setup-desc {
          color: #94a3b8;
          font-size: 14px;
          margin-bottom: 16px;
          line-height: 1.5;
        }
        .cmd-wrapper {
          display: flex;
          gap: 12px;
          margin-bottom: 12px;
        }
        .setup-cmd-large {
          flex: 1;
          padding: 16px;
          background: #0f172a;
          border: 1px solid #1f2937;
          border-radius: 10px;
          color: #10b981;
          font-family: 'JetBrains Mono', monospace;
          font-size: 14px;
          overflow-x: auto;
        }
        .copy-btn {
          background: #1f2937;
          border: 1px solid #374151;
          color: white;
          padding: 0 20px;
          border-radius: 10px;
          cursor: pointer;
          font-weight: 600;
          transition: all 0.3s;
          min-width: 90px;
        }
        .copy-btn:hover { background: #374151; transform: scale(1.05); }
        .copy-btn.copied {
          background: #10b981;
          border-color: #10b981;
          color: #0f172a;
        }

        /* Learn */
        .learn-grid {
          display: flex;
          flex-direction: column;
          gap: 16px;
        }
        .learn-card-large {
          display: flex;
          align-items: center;
          gap: 20px;
          padding: 20px;
          background: rgba(99, 102, 241, 0.05);
          border: 1px solid rgba(99, 102, 241, 0.1);
          border-radius: 16px;
          text-decoration: none;
          transition: all 0.3s;
        }
        .learn-card-large:hover {
          background: rgba(99, 102, 241, 0.1);
          transform: translateX(10px) scale(1.02);
          border-color: rgba(99, 102, 241, 0.3);
        }
        .learn-info { flex: 1; }
        .learn-title { color: white; margin-bottom: 4px; }
        .learn-url { font-size: 12px; color: #6366f1; }
        .external-arrow { color: #6366f1; font-weight: 800; }

        .chat-panel-container {
          width: 400px;
          height: 100vh;
        }

        @media (max-width: 1024px) {
          .chat-panel-container { display: none; }
          .main-content-area { border-right: none; }
        }
      `}} />
    </div>
  );
}
