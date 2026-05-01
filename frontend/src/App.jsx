import { useState } from "react";
import LandingPage from "./pages/LandingPage";
import LoadingScreen from "./components/LoadingScreen";
import Dashboard from "./pages/Dashboard";

function App() {
  const [view, setView] = useState("landing"); // landing, analyzing, dashboard
  const [projectData, setProjectData] = useState(null);

  const handleAnalyze = async (repo, level) => {
    setView("analyzing");

    try {
      const apiUrl = import.meta.env.VITE_API_URL || "http://localhost:8000";
      const response = await fetch(`${apiUrl}/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ repo_url: repo, level: level }),
      });

      let data;
      if (response.ok) {
        data = await response.json();
      } else {
        throw new Error("Analysis failed");
      }

      setProjectData(data);
      setView("dashboard");
    } catch (error) {
      console.error("Analysis failed:", error);
      alert("Failed to analyze repository. Check backend status.");
      setView("landing");
    }
  };

  const handleBackHome = () => {
    setProjectData(null);
    setView("landing");
  };

  return (
    <div className="app-container">
      {view === "landing" && <LandingPage onAnalyze={handleAnalyze} />}
      {view === "analyzing" && <LoadingScreen />}
      {view === "dashboard" && <Dashboard data={projectData} onBack={handleBackHome} />}
    </div>
  );
}

export default App;
