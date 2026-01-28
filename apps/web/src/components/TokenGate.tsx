"use client";

import { useEffect, useState } from "react";

const KEY = "biof-api-token";

export function TokenGate({ onToken }: { onToken: (token: string) => void }) {
  const [input, setInput] = useState("dev-token");

  useEffect(() => {
    const saved = localStorage.getItem(KEY);
    if (saved) {
      setInput(saved);
      onToken(saved);
    }
  }, [onToken]);

  const submit = () => {
    localStorage.setItem(KEY, input);
    onToken(input);
  };

  return (
    <section
      className="panel"
      style={{
        marginTop: "1rem",
        padding: "0.9rem",
        display: "flex",
        gap: "0.5rem",
        alignItems: "center",
        flexWrap: "wrap"
      }}
    >
      <p style={{ margin: 0, fontSize: "0.84rem", color: "var(--text-muted)" }}>API token</p>
      <input
        value={input}
        onChange={(event) => setInput(event.target.value)}
        style={{ borderRadius: 10, border: "1px solid rgba(31,47,31,0.18)", padding: "0.5rem 0.6rem", minWidth: 240 }}
      />
      <button
        type="button"
        onClick={submit}
        style={{ borderRadius: 10, border: "none", background: "var(--accent-strong)", color: "white", padding: "0.48rem 0.75rem", cursor: "pointer" }}
      >
        Save token
      </button>
    </section>
  );
}
