import styles from "./StatusBadge.module.css";

const MAP = {
  queued:    { label: "Queued",      cls: "queued"    },
  running:   { label: "Running…",    cls: "running"   },
  completed: { label: "Completed",   cls: "completed" },
  failed:    { label: "Failed",      cls: "failed"    },
};

export default function StatusBadge({ status }) {
  const { label, cls } = MAP[status] ?? { label: status, cls: "queued" };
  return <span className={`${styles.badge} ${styles[cls]}`}>{label}</span>;
}
