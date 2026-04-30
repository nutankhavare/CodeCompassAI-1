export default function SetupGuide({ data }) {
  const steps = data?.setup || [];

  return (
    <div style={styles.container}>
      <h2 style={styles.heading}>Setup Guide</h2>
      <div style={styles.list}>
        {steps.length > 0 ? (
          steps.map((s, i) => (
            <div key={i} style={styles.item}>
              <h3 style={styles.title}>{s.title}</h3>
              <div style={styles.codeBlock}>
                <code>{s.cmd}</code>
              </div>
            </div>
          ))
        ) : (
          <p style={{ color: "#94a3b8" }}>No setup instructions found.</p>
        )}
      </div>
    </div>
  );
}

const styles = {
  container: { padding: "20px", color: "white" },
  heading: { fontSize: "24px", marginBottom: "20px" },
  list: { display: "flex", flexDirection: "column", gap: "20px" },
  item: { background: "#1e293b", padding: "15px", borderRadius: "8px" },
  title: { fontSize: "16px", marginBottom: "10px", color: "#cbd5e1" },
  codeBlock: { background: "#0f172a", padding: "12px", borderRadius: "6px", fontFamily: "monospace", color: "#6366f1" }
};
