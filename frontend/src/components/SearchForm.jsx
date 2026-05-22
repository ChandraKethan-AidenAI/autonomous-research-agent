import { useState } from "react";
import styles from "./SearchForm.module.css";

export default function SearchForm({ onSubmit, loading }) {
  const [query, setQuery] = useState("");

  function handleSubmit(e) {
    e.preventDefault();
    const trimmed = query.trim();
    if (trimmed.length >= 5) onSubmit(trimmed);
  }

  return (
    <form className={styles.form} onSubmit={handleSubmit}>
      <textarea
        className={styles.textarea}
        placeholder="Enter your research question…"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        rows={3}
        disabled={loading}
        onKeyDown={(e) => {
          if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) handleSubmit(e);
        }}
      />
      <div className={styles.footer}>
        <span className={styles.hint}>⌘ + Enter to submit</span>
        <button
          type="submit"
          className={styles.btn}
          disabled={loading || query.trim().length < 5}
        >
          {loading ? (
            <>
              <span className={styles.spinner} /> Researching…
            </>
          ) : (
            "Research →"
          )}
        </button>
      </div>
    </form>
  );
}
