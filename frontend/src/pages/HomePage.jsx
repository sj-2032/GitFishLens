import { useState } from "react";
import { useRepoAnalysis } from "../hooks/useRepoAnalysis";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { ErrorBanner } from "../components/ui/ErrorBanner";
import { Spinner } from "../components/ui/Spinner";
import "../App.css";

export function HomePage() {
  const [urlInput, setUrlInput] = useState("");
  const { info, treeData, status, error, analyzeRepository } = useRepoAnalysis();

  const isLoading = status === "loading";

  async function handleSubmit(e) {
    e.preventDefault();
    await analyzeRepository(urlInput);
  }

  return (
    <section className="hero">
      <Badge variant="accent" className="tag">
        YOUR AI CODEBASE ASSISTANT
      </Badge>

      <h1>
        Understand your codebase.
        <br />
        <span>Think smarter.</span>
      </h1>

      <p className="description">
        Explore repositories, understand complex code, and ask questions about
        any GitHub project.
      </p>

      <form onSubmit={handleSubmit} className="input-box">
        <input
          type="text"
          placeholder="Paste GitHub repository URL..."
          value={urlInput}
          onChange={(e) => setUrlInput(e.target.value)}
          aria-label="GitHub repository URL"
        />
        <Button type="submit" disabled={isLoading}>
          {isLoading ? (
            <>
              <Spinner size={15} />
              Processing...
            </>
          ) : (
            "Analyze Repository"
          )}
        </Button>
      </form>

      {error && (
        <div style={{ width: "min(680px, 100%)", marginTop: 20 }}>
          <ErrorBanner message={error} />
        </div>
      )}

      {status === "success" && info && treeData && (
        <Card className="animate-rise" style={{ width: "min(760px, 100%)", marginTop: 32, textAlign: "left" }}>
          <h3 style={{ marginBottom: 8 }}>{info.full_name}</h3>
          <p style={{ color: "var(--muted)", marginBottom: 14 }}>{info.description}</p>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 10, marginBottom: 18 }}>
            <Badge>Stars: {info.stars}</Badge>
            <Badge>Forks: {info.forks}</Badge>
            <Badge>Language: {info.language}</Badge>
            <Badge>Branch: {info.default_branch}</Badge>
            <Badge variant="accent">Source Files: {treeData.total_source_files}</Badge>
          </div>

          <h4 style={{ fontSize: 14, marginBottom: 8, color: "var(--text-secondary)" }}>
            Source Files (first 20)
          </h4>
          <div style={{ display: "grid", gap: 4, fontFamily: "var(--font-mono)", fontSize: 13, color: "var(--muted)" }}>
            {treeData.source_files.slice(0, 20).map((file) => (
              <div key={file}>{file}</div>
            ))}
          </div>
        </Card>
      )}
    </section>
  );
}
