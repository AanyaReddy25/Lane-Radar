export default function StatCard({ label, value, unit, badge }) {
  return (
    <div className="stat">
      <span className="muted small">{label}</span>
      <strong>{value ?? "—"}{value != null && unit && <small> {unit}</small>}</strong>
      {badge && <span className={`badge ${badge.cls}`}>{badge.text}</span>}
    </div>
  );
}
