import { useEffect, useRef, useState } from "react";
import "./App.css";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export default function App() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const inputRef = useRef(null);

  useEffect(() => {
    return () => {
      if (preview) URL.revokeObjectURL(preview);
    };
  }, [preview]);

  function pick(f) {
    if (!f) return;
    if (!f.type.startsWith("image/")) {
      setError("Please select an image file.");
      return;
    }
    setFile(f);
    setPreview(URL.createObjectURL(f));
    setResult(null);
    setError("");
  }

  async function check() {
    if (!file) return;
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const body = new FormData();
      body.append("file", file);
      const res = await fetch(`${API_URL}/predict`, { method: "POST", body });
      const text = await res.text();
      let data = null;
      try {
        data = text ? JSON.parse(text) : null;
      } catch {
        data = null;
      }
      if (!res.ok) {
        throw new Error(data?.detail || `Server error (${res.status}).`);
      }
      setResult(data);
    } catch (e) {
      setError(
        e.message || "Could not reach the server. Is the backend running?",
      );
    } finally {
      setLoading(false);
    }
  }

  const pct = result ? Math.round(result.confidence * 100) : 0;
  const alternatives = result?.alternatives || [];

  return (
    <main className="page">
      <header>
        <h1>Leaf check</h1>
        <p>
          Upload a close-up photo of one leaf to see if your plant is healthy.
        </p>
      </header>

      <section className="panel">
        <div
          className={`drop ${preview ? "has-image" : ""}`}
          onClick={() => inputRef.current.click()}
          onDragOver={(e) => e.preventDefault()}
          onDrop={(e) => {
            e.preventDefault();
            pick(e.dataTransfer.files[0]);
          }}
        >
          {preview ? (
            <img src={preview} alt="Selected leaf" />
          ) : (
            <span>Drop a leaf photo here, or click to choose one</span>
          )}
          <input
            ref={inputRef}
            type="file"
            accept="image/*"
            hidden
            onChange={(e) => {
              pick(e.target.files[0]);
              e.target.value = "";
            }}
          />
        </div>

        <button onClick={check} disabled={!file || loading}>
          {loading ? "Checking..." : "Check leaf"}
        </button>

        {error && <p className="error">{error}</p>}
      </section>

      {result && !result.supported && (
        <section className="panel result unsure">
          <h2>Not sure</h2>
          <p>{result.message}</p>
          <p className="meta">Best guess confidence: {pct}%</p>
          {alternatives.length > 0 && (
            <>
              <h3>Top guesses</h3>
              <ul className="alts">
                {alternatives.map((alt) => (
                  <li key={alt.label}>
                    <span>{alt.label}</span>
                    <span>{Math.round(alt.confidence * 100)}%</span>
                  </li>
                ))}
              </ul>
            </>
          )}
        </section>
      )}

      {result && result.supported && (
        <section
          className={`panel result ${result.is_healthy ? "ok" : "sick"}`}
        >
          <p className="plant">{result.plant}</p>
          <h2>{result.is_healthy ? "Looks healthy" : result.condition}</h2>

          <div className="bar" aria-label={`Confidence ${pct}%`}>
            <div style={{ width: `${pct}%` }} />
          </div>
          <p className="meta">{pct}% confident</p>

          {result.care.length > 0 && (
            <>
              <h3>{result.is_healthy ? "Keep it that way" : "What to do"}</h3>
              <ul>
                {result.care.map((tip) => (
                  <li key={tip}>{tip}</li>
                ))}
              </ul>
            </>
          )}

          {alternatives.length > 1 && (
            <>
              <h3>Top guesses</h3>
              <ul className="alts">
                {alternatives.map((alt) => (
                  <li key={alt.label}>
                    <span>{alt.label}</span>
                    <span>{Math.round(alt.confidence * 100)}%</span>
                  </li>
                ))}
              </ul>
            </>
          )}
        </section>
      )}
    </main>
  );
}
