import { useState, useRef, useEffect } from "react";

export default function Chatbot({ projectData }) {
  const [messages, setMessages] = useState([
    { role: "bot", text: "Hello! Ask me anything about this project. I'm connected to the AI backend." },
  ]);
  const [input, setInput] = useState("");
  const [isTyping, setIsTyping] = useState(false);
  const scrollRef = useRef(null);

  useEffect(() => {
    scrollRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim()) return;
    const userMsg = input;
    setInput("");
    setMessages((prev) => [...prev, { role: "user", text: userMsg }]);
    setIsTyping(true);

    try {
      const apiUrl = import.meta.env.VITE_API_URL || "http://localhost:8000";
      const response = await fetch(`${apiUrl}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question: userMsg,
          repo_context: {
            summary: projectData?.summary || "",
            files: projectData?.files || [],
            readme: projectData?.readme || ""
          }
        }),
      });
      const data = await response.json();
      setMessages((prev) => [...prev, { role: "bot", text: data.answer || "No response received." }]);
    } catch (err) {
      setMessages((prev) => [...prev, { role: "bot", text: "AI service offline." }]);
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div className="chatbot-panel">
      <div className="chat-header-modern">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" style={{ color: '#6366f1' }}>
          <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
        </svg>
        <span className="header-title">Project AI Assistant</span>
      </div>

      <div className="messages-area-modern">
        {messages.map((msg, i) => (
          <div key={i} className={`msg-bubble-modern ${msg.role}`}>
            {msg.text}
          </div>
        ))}
        {isTyping && <div className="msg-bubble-modern bot typing">...</div>}
        <div ref={scrollRef} />
      </div>

      <div className="input-area-modern">
        <input
          type="text"
          className="chat-input-modern"
          placeholder="Type your question..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === "Enter" && handleSend()}
        />
        <button onClick={handleSend} className="send-btn-modern">
          Send
        </button>
      </div>

      <style dangerouslySetInnerHTML={{
        __html: `
        .chatbot-panel {
          width: 100%;
          height: 100%;
          display: flex;
          flex-direction: column;
          background: rgba(15, 23, 42, 0.5);
          border-left: 1px solid #1f2937;
        }

        .chat-header-modern {
          padding: 24px;
          display: flex;
          align-items: center;
          gap: 12px;
          border-bottom: 1px solid #1f2937;
        }

        .header-title {
          font-size: 14px;
          font-weight: 700;
          color: #f3f4f6;
          letter-spacing: 0.02em;
        }

        .messages-area-modern {
          flex: 1;
          overflow-y: auto;
          padding: 24px;
          display: flex;
          flex-direction: column;
          gap: 16px;
        }

        .msg-bubble-modern {
          max-width: 90%;
          padding: 12px 16px;
          border-radius: 12px;
          font-size: 13px;
          line-height: 1.5;
        }

        .msg-bubble-modern.user {
          align-self: flex-end;
          background: #6366f1;
          color: white;
        }

        .msg-bubble-modern.bot {
          align-self: flex-start;
          background: rgba(255, 255, 255, 0.05);
          color: #cbd5e1;
          border: 1px solid rgba(255, 255, 255, 0.05);
        }

        .input-area-modern {
          padding: 24px;
          display: flex;
          gap: 10px;
          background: rgba(15, 23, 42, 0.8);
          border-top: 1px solid #1f2937;
        }

        .chat-input-modern {
          flex: 1;
          background: #1f2937;
          border: 1px solid #374151;
          border-radius: 8px;
          padding: 10px 14px;
          color: white;
          font-size: 13px;
          outline: none;
          transition: border-color 0.2s;
        }

        .chat-input-modern:focus {
          border-color: #6366f1;
        }

        .send-btn-modern {
          background: #6366f1;
          color: white;
          border: none;
          padding: 0 16px;
          border-radius: 8px;
          font-size: 12px;
          font-weight: 700;
          cursor: pointer;
          transition: all 0.2s;
        }

        .send-btn-modern:hover {
          background: #4f46e5;
          transform: translateY(-1px);
        }
      `}} />
    </div>
  );
}
