export function recommend(min) {
  if (min == null) return null;
  if (min < 10) return { cls: "green", title: "Short wait", text: "Good choice! This lane has a short estimated waiting time." };
  if (min <= 30) return { cls: "yellow", title: "Moderate wait", text: "Moderate waiting time. You can wait here or consider another lane." };
  return { cls: "red", title: "Long wait", text: "Long waiting time. You may want to consider another checkout lane." };
}

export default function Recommendation({ minutes, corrected }) {
  const r = recommend(minutes);
  if (!r) return <div className="notice err">The backend did not return an estimated waiting time.</div>;
  return (
    <section className={`final ${r.cls}`} aria-live="polite">
      <span className="dot" aria-hidden="true" />
      <div>
        <span className="small">{corrected ? "Final estimate (using your corrections)" : "Estimated checkout time"}</span>
        <div className="big-time">{minutes} <small>min</small></div>
      </div>
      <div className="msg"><b>{r.title}</b><p>{r.text}</p></div>
    </section>
  );
}
