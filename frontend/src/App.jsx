import { useState, useEffect, useRef } from "react";
import SearchForm from "./components/SearchForm";
import StatusBadge from "./components/StatusBadge";
import ReportViewer from "./components/ReportViewer";
import styles from "./App.module.css";

const POLL_INTERVAL_MS = 2000;

export default function App() {
  const [phase, setPhase] = useState("idle"); // idle | loading | polling | done | error
  const [runId, setRunId] = useState(null);
  const [status, setStatus] = useState(null);
  const [report, setReport] = useState(null);
  const [error, setError] = useState(null);
  const [query, setQuery] = useState("");
  const pollRef = useRef(null);

  function stopPolling() {
    if (pollRef.current) {
      clearInterval(pollRef.current);
      pollRef.current = null;
    }
  }

  async function handleSubmit(q) {
    setQuery(q);
    setPhase("loading");
    setError(null);
    setReport(null);
    setRunId(null);
    setStatus(null);
    stopPolling();

    try {
      const res = await fetch("/research", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: q }),
      });
      if (!res.ok) throw new Error(`POST /research → ${res.status}`);
      const data = await res.json();
      setRunId(data.run_id);
      setStatus(data.status);
      setPhase("polling");
    } catch (err) {
      setError(err.message);
      setPhase("error");
    }
  }

  // Start polling once we have a run_id
  useEffect(() => {
    if (phase !== "polling" || !runId) return;

    async function poll() {
      try {
        const res = await fetch(`/status/${runId}`);
        if (!res.ok) throw new Error(`GET /status → ${res.status}`);
        const data = await res.json();
        setStatus(data.status);

        if (data.status === "completed") {
          stopPolling();
          setReport(data.final_report);
          setPhase("done");
        } else if (data.status === "failed") {
          stopPolling();
          setError(data.error ?? "Agent run failed.");
          setPhase("error");
        }
      } catch (err) {
        stopPolling();
        setError(err.message);
        setPhase("error");
      }
    }

    poll(); // immediate first call
    pollRef.current = setInterval(poll, POLL_INTERVAL_MS);
    return stopPolling;
  }, [phase, runId]);

  const isLoading = phase === "loading" || phase === "polling";

  return (
    <div className={styles.layout}>
      <header className={styles.header}>
        <div className={styles.logo}>
          <span className={styles.logoIcon}>⬡</span>
          <span>Research Agent</span>
        </div>
        <p className={styles.tagline}>
          LangGraph · Vertex AI · ChromaDB
        </p>
      </header>

      <main className={styles.main}>
        <SearchForm onSubmit={handleSubmit} loading={isLoading} />

        {/* Run status row */}
        {runId && (
          <div className={styles.statusRow}>
            <span className={styles.runId}>run/{runId.slice(0, 8)}</span>
            <StatusBadge status={status} />
            {phase === "polling" && (
              <span className={styles.pollHint}>polling every 2s…</span>
            )}
          </div>
        )}

        {/* Pipeline steps while running */}
        {phase === "polling" && (
          <PipelineProgress status={status} />
        )}

        {/* Error */}
        {phase === "error" && (
          <div className={styles.errorBox}>
            <strong>Error:</strong> {error}
          </div>
        )}

        {/* Report */}
        {phase === "done" && report && (
          <ReportViewer report={report} />
        )}
      </main>
    </div>
  );
}

const STEPS = [
  { key: "memory_lookup_done", label: "Memory lookup" },
  { key: "planning_done",      label: "Planning" },
  { key: "search_done",        label: "Web search" },
  { key: "code_done",          label: "Code execution" },
  { key: "memory_saved",       label: "Memory save" },
  { key: "report_drafted",     label: "Report draft" },
  { key: "critic_passed",      label: "Critic review" },
  { key: "completed",          label: "Finalize" },
];

function PipelineProgress({ status }) {
  const currentIdx = STEPS.findLastIndex((s) => s.key === status);

  return (
    <div className={styles.pipeline}>
      {STEPS.map((step, i) => {
        const done    = i < currentIdx;
        const active  = i === currentIdx;
        const pending = i > currentIdx;
        return (
          <div
            key={step.key}
            className={`${styles.step} ${done ? styles.done : ""} ${active ? styles.active : ""} ${pending ? styles.pending : ""}`}
          >
            <span className={styles.stepDot} />
            <span className={styles.stepLabel}>{step.label}</span>
          </div>
        );
      })}
    </div>
  );
}
