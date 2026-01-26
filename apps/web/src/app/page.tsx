export default function HomePage() {
  return (
    <main className="page-shell">
      <section className="panel rise-in" style={{ padding: "2rem" }}>
        <p
          style={{
            letterSpacing: "0.18em",
            textTransform: "uppercase",
            fontSize: "0.75rem",
            color: "var(--accent)"
          }}
        >
          BioF Research OS
        </p>
        <h1
          style={{
            margin: "0.6rem 0 0",
            fontFamily: "var(--font-display)",
            fontSize: "clamp(1.7rem, 4vw, 3.2rem)",
            lineHeight: 1.08
          }}
        >
          Evidence-first AI workflow for biomedical teams
        </h1>
        <p style={{ marginTop: "1rem", maxWidth: 660, color: "var(--text-muted)", lineHeight: 1.65 }}>
          Full query workspace, citation-backed answers, hybrid retrieval, and graph reasoning in a
          recruiter-grade product shell.
        </p>
      </section>
    </main>
  );
}
