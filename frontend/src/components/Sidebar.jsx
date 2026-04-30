export default function Sidebar({ activeSection, setActiveSection }) {
  const menuItems = ["Summary", "Architecture", "Where to Start", "Setup Guide", "Learn"];

  return (
    <nav className="sidebar-nav">
      <div className="sidebar-branding">
        <h1 className="logo-text">CodeCompass</h1>
      </div>

      <div className="menu-container">
        {menuItems.map((item) => (
          <button
            key={item}
            onClick={() => setActiveSection(item)}
            className={`menu-button ${activeSection === item ? "active" : ""}`}
          >
            <div className="active-glow"></div>
            <span className="menu-text">{item}</span>
          </button>
        ))}
      </div>



      <style dangerouslySetInnerHTML={{ __html: `
        .sidebar-nav {
          width: 280px;
          height: 100vh;
          background: #0f172a;
          display: flex;
          flex-direction: column;
          padding: 40px 0;
          flex-shrink: 0;
        }

        .sidebar-branding {
          padding: 0 40px;
          margin-bottom: 60px;
        }

        .logo-text {
          font-size: 22px;
          font-weight: 800;
          color: white;
          letter-spacing: -0.03em;
        }

        .menu-container {
          display: flex;
          flex-direction: column;
          gap: 8px;
          padding: 0 20px;
        }

        .menu-button {
          position: relative;
          padding: 16px 20px;
          text-align: left;
          background: transparent;
          border: none;
          color: #64748b;
          font-size: 15px;
          font-weight: 600;
          cursor: pointer;
          transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
          border-radius: 12px;
          overflow: hidden;
          display: flex;
          align-items: center;
        }

        .menu-button:hover {
          color: #f8fafc;
          background: rgba(255, 255, 255, 0.03);
          transform: scale(1.02);
        }

        .menu-button.active {
          color: white;
          background: rgba(99, 102, 241, 0.1);
        }

        .active-glow {
          position: absolute;
          left: 0;
          width: 4px;
          height: 0%;
          background: #6366f1;
          transition: height 0.3s ease;
          border-radius: 0 4px 4px 0;
          box-shadow: 0 0 15px rgba(99, 102, 241, 0.5);
        }

        .menu-button.active .active-glow {
          height: 60%;
        }

        .menu-text {
          position: relative;
          z-index: 2;
        }
      `}} />
    </nav>
  );
}
