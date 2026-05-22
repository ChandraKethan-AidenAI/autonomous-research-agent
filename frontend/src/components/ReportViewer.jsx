import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import styles from "./ReportViewer.module.css";

export default function ReportViewer({ report }) {
  const {
    report_markdown,
    critic_score,
    retries_used,
    search_result_count,
    memory_hit_count,
    completed_at,
  } = report;

  const scoreColor =
    critic_score >= 0.8 ? "var(--green)" :
    critic_score >= 0.6 ? "var(--yellow)" :
    "var(--red)";

  return (
    <div className={styles.container}>
      <div className={styles.meta}>
        <MetaItem label="Confidence" value={`${Math.round(critic_score * 100)}%`} color={scoreColor} />
        <MetaItem label="Web results" value={search_result_count} />
        <MetaItem label="Memory hits" value={memory_hit_count} />
        <MetaItem label="Retries" value={retries_used} />
        <MetaItem label="Completed" value={new Date(completed_at).toLocaleTimeString()} />
      </div>

      <div className={styles.report}>
        <ReactMarkdown remarkPlugins={[remarkGfm]}>
          {report_markdown}
        </ReactMarkdown>
      </div>
    </div>
  );
}

function MetaItem({ label, value, color }) {
  return (
    <div className={styles.metaItem}>
      <span className={styles.metaLabel}>{label}</span>
      <span className={styles.metaValue} style={color ? { color } : {}}>
        {value}
      </span>
    </div>
  );
}
