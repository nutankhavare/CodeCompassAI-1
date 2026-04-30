export default function Learn({ data }) {
  const courses = data?.learn || [];

  return (
    <div style={styles.container}>
      <h2 style={styles.heading}>Learning Center ⭐</h2>
      <div style={styles.grid}>
        {courses.length > 0 ? (
          courses.map((c, i) => (
            <div key={i} style={styles.card}>
              <h3 style={styles.cardTitle}>{c.title}</h3>
              <button 
                onClick={() => window.open(c.link, "_blank")}
                style={styles.button}
              >
                Watch
              </button>
            </div>
          ))
        ) : (
          <p style={{ color: "#94a3b8" }}>No learning resources available.</p>
        )}
      </div>
    </div>
  );
}

const styles = {
  container: { padding: "20px", color: "white" },
  heading: { fontSize: "24px", marginBottom: "20px" },
  grid: { display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(200px, 1fr))", gap: "20px" },
  card: { background: "#1e293b", padding: "20px", borderRadius: "12px", textAlign: "center", border: "1px solid #334155" },
  cardTitle: { fontSize: "16px", marginBottom: "15px" },
  button: { background: "#6366f1", color: "white", border: "none", padding: "8px 20px", borderRadius: "6px", cursor: "pointer", fontWeight: "bold" }
};
