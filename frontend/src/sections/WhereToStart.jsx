export default function WhereToStart({ data }) {
  const points = data?.startPoints || [];

  return (
    <div style={styles.container}>
      <h2 style={styles.heading}>Where to Start?</h2>
      <p style={styles.text}>Follow these entry points to understand the project structure.</p>
      
      <div style={styles.list}>
        {points.length > 0 ? (
          points.map((p, i) => (
            <div key={i} style={styles.item}>
              <div style={styles.number}>{i + 1}</div>
              <div>
                <code style={styles.path}>{p.path}</code>
                <p style={styles.desc}>{p.desc}</p>
              </div>
            </div>
          ))
        ) : (
          <p style={styles.text}>No entry points available.</p>
        )}
      </div>
    </div>
  );
}

const styles = {
  container: { padding: "20px", color: "white" },
  heading: { fontSize: "24px", marginBottom: "20px" },
  text: { fontSize: "16px", color: "#94a3b8", marginBottom: "30px" },
  list: { display: "flex", flexDirection: "column", gap: "20px" },
  item: { display: "flex", gap: "15px", alignItems: "flex-start", background: "#1e293b", padding: "15px", borderRadius: "8px" },
  number: { background: "#6366f1", width: "24px", height: "24px", borderRadius: "50%", display: "flex", justifyContent: "center", alignItems: "center", fontSize: "12px", fontWeight: "bold", flexShrink: 0 },
  path: { color: "#818cf8", fontSize: "14px", fontWeight: "bold" },
  desc: { color: "#94a3b8", fontSize: "14px", marginTop: "5px" }
};
