export default function Summary({ data }) {
  return (
    <div style={styles.container}>
      <h2 style={styles.heading}>Project Summary</h2>
      <p style={styles.text}>
        {data?.summary || "Loading summary..."}
      </p>
      
      <div style={styles.techStack}>
        <h3 style={styles.subHeading}>Tech Stack</h3>
        <div style={styles.tags}>
          {(data?.techStack || []).map((tech) => (
            <span key={tech} style={styles.tag}>{tech}</span>
          ))}
        </div>
      </div>
    </div>
  );
}

const styles = {
  container: { padding: "20px", color: "white" },
  heading: { fontSize: "24px", marginBottom: "20px" },
  text: { fontSize: "16px", lineHeight: "1.6", color: "#94a3b8", marginBottom: "30px" },
  subHeading: { fontSize: "18px", marginBottom: "15px", color: "#cbd5e1" },
  tags: { display: "flex", gap: "10px", flexWrap: "wrap" },
  tag: { padding: "8px 16px", background: "#1e293b", borderRadius: "20px", fontSize: "14px", border: "1px solid #334155" },
};
