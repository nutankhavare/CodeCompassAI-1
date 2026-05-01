import { useState, useEffect } from "react";
import Sidebar from "../components/Sidebar";
import Chatbot from "../components/Chatbot";

export default function Dashboard({ data, onBack }) {
  const [activeSection, setActiveSection] = useState("Summary");
  const [copiedId, setCopiedId] = useState(null);
  const [stepStatus, setStepStatus] = useState({});

  // Chatbot Resizing State
  const [chatWidth, setChatWidth] = useState(() => parseInt(localStorage.getItem('chatWidth')) || 400);
  const [isChatCollapsed, setIsChatCollapsed] = useState(false);
  const [isDragging, setIsDragging] = useState(false);

  useEffect(() => {
    localStorage.setItem('chatWidth', chatWidth);
  }, [chatWidth]);

  useEffect(() => {
    const handleMouseMove = (e) => {
      if (!isDragging) return;
      const newWidth = document.body.clientWidth - e.clientX;
      if (newWidth >= 300 && newWidth <= 800) {
        setChatWidth(newWidth);
      }
    };
    const handleMouseUp = () => setIsDragging(false);

    if (isDragging) {
      document.addEventListener('mousemove', handleMouseMove);
      document.addEventListener('mouseup', handleMouseUp);
    }
    return () => {
      document.removeEventListener('mousemove', handleMouseMove);
      document.removeEventListener('mouseup', handleMouseUp);
    };
  }, [isDragging]);

  const handleCopy = (text, id) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const toggleStepStatus = (index, status) => {
    setStepStatus(prev => ({ ...prev, [index]: status }));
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
        const isSummaryObj = typeof data.summary === 'object' && data.summary !== null;
        return (
          <section className="glass-card active-view animate-fade-slide">
            <div className="section-header-flex">
              <h2 className="section-title">Project Summary</h2>
              {data.confidence && (
                <div className={`confidence-badge confidence-${data.confidence.level?.toLowerCase()}`}>
                  <span className="confidence-label">Confidence: {data.confidence.level}</span>
                  <div className="confidence-tooltip">{data.confidence.reason}</div>
                </div>
              )}
            </div>
            
            {isSummaryObj ? (
              <div className="structured-summary">
                <h3 className="summary-one-liner">{data.summary.one_liner}</h3>
                
                <div className="summary-block">
                  <h4 className="tech-label">What it does</h4>
                  <p className="summary-text">{data.summary.what_it_does}</p>
                </div>
                
                <div className="summary-block">
                  <h4 className="tech-label">Key Features</h4>
                  <ul className="summary-features-list">
                    {data.summary.features?.map((feature, idx) => (
                      <li key={idx} className="summary-feature-item">{feature}</li>
                    ))}
                  </ul>
                </div>
                
                <div className="summary-block">
                  <h4 className="tech-label">Core Purpose</h4>
                  <p className="summary-purpose">{data.summary.purpose}</p>
                </div>
              </div>
            ) : (
              <p className="summary-text">{data.summary}</p>
            )}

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
        if (!archNodes || archNodes.length === 0) {
          return (
            <section className="glass-card active-view animate-fade-slide">
              <h2 className="section-title">System Architecture</h2>
              <div style={{padding: '40px', textAlign: 'center', color: '#94a3b8', fontSize: '16px', background: 'rgba(0,0,0,0.2)', borderRadius: '12px', marginTop: '20px'}}>
                ⚠️ Unable to detect architecture
              </div>
            </section>
          );
        }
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
                    <span className="point-index">{point.order || i + 1}</span>
                    <h3 className="point-title">{point.title || "Key File"}</h3>
                  </div>
                  
                  {point.path && (
                    <code className="path-text-large" style={{display: 'block', marginBottom: '12px'}}>
                      {point.path}
                    </code>
                  )}
                  
                  {point.why ? (
                    <div className="point-details">
                      <p className="point-desc-row"><strong>Why:</strong> {point.why}</p>
                      <p className="point-desc-row"><strong>Look for:</strong> {point.what_to_look_for}</p>
                      <p className="point-desc-row" style={{color: '#818cf8', marginTop: '8px'}}><strong>Next Step ➜</strong> {point.next_step}</p>
                      
                      <div className="point-meta" style={{display: 'flex', gap: '10px', marginTop: '16px'}}>
                        {point.confidence && (
                          <span className={`confidence-badge confidence-${point.confidence.toLowerCase()}`} style={{padding: '4px 8px', fontSize: '10px'}}>
                            Confidence: {point.confidence}
                          </span>
                        )}
                      </div>
                    </div>
                  ) : (
                    <p className="desc-text-large">{point.desc}</p>
                  )}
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
                  <div className="setup-header" style={{display: 'flex', alignItems: 'center', flexWrap: 'wrap'}}>
                    <span className="step-badge" style={{marginRight: '12px'}}>Step {item.step || i + 1}</span>
                    <h3 className="setup-step-title" style={{marginRight: 'auto'}}>
                      {item.type === 'preview' && <span style={{marginRight: '8px'}}>🌐</span>}
                      {item.title}
                    </h3>
                    <div style={{display: 'flex', alignItems: 'center', gap: '8px'}}>
                      {item.confidence && (
                        <span className={`confidence-badge confidence-${item.confidence.toLowerCase()}`} style={{padding: '4px 8px', fontSize: '10px'}}>
                          Conf: {item.confidence}
                        </span>
                      )}
                      <select 
                        value={stepStatus[i] || 'not started'}
                        onChange={(e) => toggleStepStatus(i, e.target.value)}
                        style={{
                          background: 'rgba(15, 23, 42, 0.8)', color: '#cbd5e1', border: '1px solid rgba(255,255,255,0.1)', 
                          borderRadius: '6px', padding: '4px 8px', fontSize: '11px', outline: 'none', cursor: 'pointer'
                        }}
                      >
                        <option value="not started">○ Not Started</option>
                        <option value="in progress">⏳ In Progress</option>
                        <option value="completed">✓ Completed</option>
                      </select>
                    </div>
                  </div>
                  
                  <div style={{display: 'flex', gap: '12px', marginBottom: '12px', flexWrap: 'wrap'}}>
                    {item.terminal && (
                      <div className="terminal-info" style={{fontSize: '13px', color: '#94a3b8', background: 'rgba(0,0,0,0.2)', padding: '6px 12px', borderRadius: '6px', display: 'inline-block'}}>
                        <span style={{color: '#f472b6'}}>💻 {item.terminal}</span> | 📂 <code>{item.working_dir}</code>
                      </div>
                    )}
                    {item.effort && (
                      <div style={{fontSize: '13px', color: '#fbbf24', background: 'rgba(251, 191, 36, 0.1)', padding: '6px 12px', borderRadius: '6px', display: 'inline-block'}}>
                        ⏱️ Effort: {item.effort}
                      </div>
                    )}
                  </div>

                  {item.goal && <p className="point-desc-row" style={{marginBottom: '8px'}}><strong>Goal:</strong> {item.goal}</p>}
                  {item.why && <p className="point-desc-row" style={{marginBottom: '16px'}}><strong>Why:</strong> {item.why}</p>}
                  
                  {item.description && !item.goal && <p className="setup-desc">{item.description}</p>}

                  {item.type === 'preview' && item.demo_url && (
                    <div style={{marginTop: '16px', marginBottom: '16px'}}>
                      <a href={item.demo_url} target="_blank" rel="noreferrer" style={{
                        display: 'inline-flex', alignItems: 'center', gap: '8px', background: '#6366f1', color: '#fff', 
                        padding: '10px 20px', borderRadius: '8px', textDecoration: 'none', fontWeight: 'bold', fontSize: '14px',
                        boxShadow: '0 4px 14px 0 rgba(99, 102, 241, 0.39)', transition: 'transform 0.2s'
                      }}
                      onMouseOver={(e) => e.currentTarget.style.transform = 'translateY(-2px)'}
                      onMouseOut={(e) => e.currentTarget.style.transform = 'translateY(0)'}
                      >
                        🚀 Open Live Demo
                      </a>
                    </div>
                  )}
                  
                  {item.commands && item.commands.length > 1 && !item.commands[0].includes("Choose one of") && (
                    <div style={{display: 'flex', justifyContent: 'flex-end', marginBottom: '8px'}}>
                      <button 
                        className={`copy-btn ${copiedId === `all-${i}` ? 'copied' : ''}`}
                        onClick={() => handleCopy(item.commands.join('\n'), `all-${i}`)}
                        style={{background: 'rgba(255,255,255,0.1)', color: '#f8fafc', padding: '4px 12px'}}
                      >
                        {copiedId === `all-${i}` ? 'All Copied!' : '📋 Copy All'}
                      </button>
                    </div>
                  )}
                  
                  {item.commands && item.commands.map((cmd, cmdIdx) => {
                    const uniqueId = `${i}-${cmdIdx}`;
                    const isInstruction = cmd.includes("Choose one of the options") || cmd.includes("Open:");
                    return (
                      <div key={cmdIdx} className="cmd-wrapper" style={isInstruction ? {background: 'transparent', border: 'none', padding: '0 0 16px 0'} : {}}>
                        <code className="setup-cmd-large" style={isInstruction ? {color: '#94a3b8', fontStyle: 'italic', background: 'transparent'} : {}}>{cmd}</code>
                        {!isInstruction && (
                          <button 
                            className={`copy-btn ${copiedId === uniqueId ? 'copied' : ''}`}
                            onClick={() => handleCopy(cmd, uniqueId)}
                          >
                            {copiedId === uniqueId ? 'Copied!' : 'Copy'}
                          </button>
                        )}
                      </div>
                    );
                  })}
                  
                  {/* Fallback for old cached data format */}
                  {item.cmd && !item.commands && !item.run_options && (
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

                  {/* Static Project Multi-Options */}
                  {item.run_options && item.run_options.length > 0 && (
                    <div className="run-options-container" style={{marginTop: '20px'}}>
                      <h4 style={{color: '#f8fafc', marginBottom: '16px', fontSize: '15px', fontWeight: '600'}}>Choose a hosting method:</h4>
                      <div className="run-options-grid" style={{display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '16px'}}>
                        {item.run_options.map((opt, optIdx) => {
                          const uniqueOptId = `opt-${i}-${optIdx}`;
                          return (
                            <div key={optIdx} className="run-option-card" style={{background: 'rgba(15, 23, 42, 0.5)', padding: '20px', borderRadius: '12px', border: opt.is_recommended ? '1px solid #10b981' : '1px solid rgba(99, 102, 241, 0.2)', position: 'relative'}}>
                              <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px'}}>
                                <h5 style={{color: '#818cf8', margin: '0', fontSize: '15px'}}>{opt.name}</h5>
                                {opt.is_recommended && (
                                  <span style={{background: '#10b981', color: '#022c22', fontSize: '10px', fontWeight: 'bold', padding: '2px 8px', borderRadius: '10px', textTransform: 'uppercase'}}>Recommended</span>
                                )}
                              </div>
                              {opt.name === "Direct Open" && (
                                <div style={{fontSize: '11px', color: '#fb923c', marginBottom: '12px', fontStyle: 'italic'}}>
                                  ⚠️ Direct open may cause issues (CORS, asset paths) → use server if possible.
                                </div>
                              )}
                              
                              {opt.commands && opt.commands.map((cmd, cIdx) => {
                                const isOptInstruction = cmd.includes("Right-click") || cmd.includes("Open index.html") || cmd.includes("Double-click");
                                return (
                                  <div key={cIdx} className="cmd-wrapper" style={{marginBottom: '12px', background: isOptInstruction ? 'transparent' : '', border: isOptInstruction ? 'none' : ''}}>
                                    <code className="setup-cmd-large" style={{fontSize: '13px', color: isOptInstruction ? '#94a3b8' : '', fontStyle: isOptInstruction ? 'italic' : 'normal', background: isOptInstruction ? 'transparent' : ''}}>{cmd}</code>
                                    {!isOptInstruction && (
                                      <button 
                                        className={`copy-btn ${copiedId === `${uniqueOptId}-${cIdx}` ? 'copied' : ''}`}
                                        onClick={() => handleCopy(cmd, `${uniqueOptId}-${cIdx}`)}
                                        style={{padding: '6px 10px', fontSize: '11px'}}
                                      >
                                        {copiedId === `${uniqueOptId}-${cIdx}` ? 'Copied!' : 'Copy'}
                                      </button>
                                    )}
                                  </div>
                                );
                              })}
                              
                              {opt.success_check && (
                                <div style={{fontSize: '13px', color: '#10b981', marginTop: '12px', display: 'flex', gap: '8px', alignItems: 'flex-start', background: 'rgba(16, 185, 129, 0.1)', padding: '8px 12px', borderRadius: '6px'}}>
                                  <span style={{fontWeight: 'bold'}}>✓</span>
                                  <span>{opt.success_check}</span>
                                </div>
                              )}
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}

                  {item.expected_output && (
                    <div className="setup-output" style={{marginTop: '16px', padding: '12px', background: 'rgba(16, 185, 129, 0.05)', borderLeft: '3px solid #10b981', borderRadius: '4px'}}>
                      <strong style={{color: '#10b981', fontSize: '13px', display: 'block', marginBottom: '4px'}}>Expected Output:</strong>
                      <span style={{color: '#d1d5db', fontSize: '14px'}}>{item.expected_output}</span>
                    </div>
                  )}

                  {item.common_errors && item.common_errors.length > 0 && (
                    <div className="setup-errors" style={{marginTop: '16px', padding: '12px', background: 'rgba(239, 68, 68, 0.05)', borderLeft: '3px solid #ef4444', borderRadius: '4px'}}>
                      <strong style={{color: '#ef4444', fontSize: '13px', display: 'block', marginBottom: '8px'}}>Troubleshooting:</strong>
                      <ul style={{margin: 0, paddingLeft: '20px', color: '#cbd5e1', fontSize: '14px'}}>
                        {item.common_errors.map((err, eIdx) => (
                          <li key={eIdx} style={{marginBottom: '6px'}}>
                            <strong style={{color: '#f8fafc'}}>{err.issue}</strong>: {err.fix}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </section>
        );
      case "Learn":
        const getHostname = (url) => {
          try {
            return new URL(url).hostname;
          } catch (e) {
            return url || "Unknown resource";
          }
        };

        return (
          <section className="glass-card active-view animate-fade-slide">
            <h2 className="section-title">Learning Path</h2>
            <div className="learn-grid">
              {data.learn?.map((item, i) => (
                <a key={i} href={item.link || "#"} target="_blank" rel="noreferrer" className="learn-card-large">
                  <div className="learn-icon">📚</div>
                  <div className="learn-info">
                    <h4 className="learn-title">{item.title}</h4>
                    <p className="learn-url">{getHostname(item.link)}</p>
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

      <div 
        className={`chatbot-wrapper ${isChatCollapsed ? 'collapsed' : ''}`}
        style={{ 
          width: isChatCollapsed ? 40 : chatWidth,
          transition: isDragging ? 'none' : 'width 0.3s cubic-bezier(0.4, 0, 0.2, 1)'
        }}
      >
        {!isChatCollapsed && (
          <div 
            className="resizer-handle"
            onMouseDown={(e) => { e.preventDefault(); setIsDragging(true); }}
          />
        )}
        
        <div className="chatbot-controls" style={{ justifyContent: isChatCollapsed ? 'center' : 'space-between' }}>
          <button 
            className="chat-toggle-btn"
            onClick={() => setIsChatCollapsed(!isChatCollapsed)}
            title={isChatCollapsed ? "Expand Chat" : "Collapse Chat"}
          >
            {isChatCollapsed ? "◀" : "▶"}
          </button>
          {!isChatCollapsed && (
            <div className="snap-buttons">
              <button onClick={() => setChatWidth(300)}>S</button>
              <button onClick={() => setChatWidth(400)}>M</button>
              <button onClick={() => setChatWidth(600)}>L</button>
            </div>
          )}
        </div>

        <div className="chatbot-content-area" style={{ display: isChatCollapsed ? 'none' : 'flex' }}>
          <Chatbot />
        </div>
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

        /* Confidence Badge */
        .section-header-flex {
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
          margin-bottom: 24px;
        }
        .section-title {
          font-size: 32px;
          font-weight: 800;
          margin-bottom: 0;
          background: linear-gradient(to right, #fff, #818cf8);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
        }
        .confidence-badge {
          position: relative;
          padding: 6px 12px;
          border-radius: 8px;
          font-size: 12px;
          font-weight: 700;
          cursor: help;
          border: 1px solid transparent;
        }
        .confidence-high { background: rgba(16, 185, 129, 0.1); color: #10b981; border-color: rgba(16, 185, 129, 0.3); }
        .confidence-medium { background: rgba(245, 158, 11, 0.1); color: #f59e0b; border-color: rgba(245, 158, 11, 0.3); }
        .confidence-low { background: rgba(239, 68, 68, 0.1); color: #ef4444; border-color: rgba(239, 68, 68, 0.3); }
        
        .confidence-tooltip {
          visibility: hidden;
          position: absolute;
          top: 120%;
          right: 0;
          background: #1e293b;
          color: #e2e8f0;
          padding: 10px;
          border-radius: 6px;
          width: max-content;
          max-width: 250px;
          font-size: 11px;
          font-weight: 400;
          z-index: 10;
          opacity: 0;
          transition: opacity 0.2s;
          box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.5);
          border: 1px solid #334155;
        }
        .confidence-badge:hover .confidence-tooltip {
          visibility: visible;
          opacity: 1;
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

        /* Structured Summary */
        .structured-summary {
          display: flex;
          flex-direction: column;
          gap: 24px;
        }
        .summary-one-liner {
          font-size: 22px;
          font-weight: 700;
          color: #f3f4f6;
          line-height: 1.4;
        }
        .summary-block {
          background: rgba(15, 23, 42, 0.3);
          padding: 24px;
          border-radius: 12px;
          border: 1px solid rgba(255, 255, 255, 0.05);
        }
        .summary-features-list {
          list-style: none;
          padding: 0;
          margin: 0;
        }
        .summary-feature-item {
          color: #cbd5e1;
          font-size: 16px;
          margin-bottom: 12px;
          padding-left: 28px;
          position: relative;
          line-height: 1.5;
        }
        .summary-feature-item:last-child {
          margin-bottom: 0;
        }
        .summary-feature-item::before {
          content: '→';
          position: absolute;
          left: 0;
          color: #6366f1;
          font-weight: bold;
          font-size: 18px;
        }
        .summary-purpose {
          color: #a5b4fc;
          font-size: 16px;
          line-height: 1.6;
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
          transform: scale(1.01);
        }
        .point-header {
          display: flex;
          align-items: center;
          gap: 16px;
          margin-bottom: 12px;
        }
        .point-title {
          font-size: 18px;
          color: #f3f4f6;
          margin: 0;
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
          flex-shrink: 0;
        }
        .path-text-large {
          color: #a5b4fc;
          font-size: 15px;
          font-weight: 600;
          background: rgba(99, 102, 241, 0.1);
          padding: 6px 12px;
          border-radius: 6px;
          width: max-content;
        }
        .desc-text-large {
          color: #94a3b8;
          font-size: 15px;
          padding-left: 44px;
        }
        .point-desc-row {
          color: #cbd5e1;
          font-size: 15px;
          margin-bottom: 6px;
          line-height: 1.5;
        }
        .point-desc-row strong {
          color: #f8fafc;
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

        .chatbot-wrapper {
          position: relative;
          height: 100vh;
          background: rgba(15, 23, 42, 0.6);
          backdrop-filter: blur(12px);
          border-left: 1px solid rgba(255,255,255,0.1);
          display: flex;
          flex-direction: column;
          flex-shrink: 0;
        }

        .chatbot-wrapper.collapsed {
          cursor: pointer;
        }

        .resizer-handle {
          position: absolute;
          left: -4px;
          top: 0;
          bottom: 0;
          width: 8px;
          cursor: col-resize;
          z-index: 50;
          transition: background 0.2s;
        }
        
        .resizer-handle:hover, .resizer-handle:active {
          background: rgba(99, 102, 241, 0.5);
        }

        .chatbot-controls {
          display: flex;
          align-items: center;
          padding: 8px 12px;
          border-bottom: 1px solid rgba(255,255,255,0.05);
          height: 40px;
        }

        .chat-toggle-btn {
          background: transparent;
          border: none;
          color: #94a3b8;
          cursor: pointer;
          padding: 4px;
          border-radius: 4px;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: all 0.2s;
        }
        
        .chat-toggle-btn:hover {
          color: white;
          background: rgba(255,255,255,0.1);
        }

        .snap-buttons {
          display: flex;
          gap: 4px;
        }

        .snap-buttons button {
          background: rgba(255,255,255,0.05);
          border: 1px solid rgba(255,255,255,0.1);
          color: #94a3b8;
          font-size: 10px;
          padding: 2px 6px;
          border-radius: 4px;
          cursor: pointer;
          transition: all 0.2s;
        }

        .snap-buttons button:hover {
          background: rgba(99, 102, 241, 0.2);
          color: white;
          border-color: rgba(99, 102, 241, 0.5);
        }

        .chatbot-content-area {
          flex: 1;
          overflow: hidden;
          display: flex;
          flex-direction: column;
        }

        @media (max-width: 1024px) {
          .chatbot-wrapper { display: none; }
          .main-content-area { border-right: none; }
        }

        @media (max-width: 768px) {
          .chatbot-wrapper {
            display: flex;
            width: 100% !important;
          }
          .resizer-handle, .snap-buttons, .chatbot-controls {
            display: none;
          }
        }
      `}} />
    </div>
  );
}
