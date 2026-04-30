export default function Architecture({ data }) {
  const steps = data?.architecture ? data.architecture.split("→").map(s => s.trim()) : ["User", "System"];

  return (
    <div style={styles.container}>
      <h2 style={styles.heading}>System Architecture</h2>
      <p style={styles.text}>A high-level overview of how the data flows through the application.</p>
      
      <div style={styles.diagram}>
        {steps.map((step, index) => (
          <div key={index} style={{ display: "flex", flexDirection: "column", alignItems: "center" }}>
            <div style={styles.box}>{step}</div>
            {index < steps.length - 1 && <div style={styles.arrow}>↓</div>}
          </div>
        ))}
      </div>
    </div>
  );
}

const styles = {
  container: { padding: "20px", color: "white" },
  heading: { fontSize: "24px", marginBottom: "20px" },
  text: { fontSize: "16px", color: "#94a3b8", marginBottom: "40px" },
  diagram: { display: "flex", flexDirection: "column", alignItems: "center", gap: "10px" },
  box: { padding: "15px 30px", background: "#1e293b", border: "1px solid #6366f1", borderRadius: "8px", width: "250px", textAlign: "center", fontWeight: "bold" },
  arrow: { fontSize: "24px", color: "#6366f1" }
};
