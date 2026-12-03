export default function Stepper({ label, value, aiValue, onChange }) {
  const edited = value !== aiValue;
  return (
    <div className="row">
      <div>
        <b>{label}</b>
        <div className="small muted">AI detected: {aiValue}</div>
      </div>
      <div className="stepper">
        <button className="btn ghost sq" aria-label={`Decrease ${label}`} onClick={() => onChange(Math.max(0, value - 1))}>−</button>
        <output>{value}</output>
        <button className="btn ghost sq" aria-label={`Increase ${label}`} onClick={() => onChange(value + 1)}>+</button>
      </div>
      <span className={`badge ${edited ? "user" : "ai"}`}>{edited ? "User corrected" : "AI detected"}</span>
    </div>
  );
}
