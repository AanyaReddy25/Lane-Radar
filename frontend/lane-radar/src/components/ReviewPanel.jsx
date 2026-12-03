import { useState } from "react";
import Stepper from "./Stepper";

export const LEVELS = [["full", "Full"], ["half", "Half-filled"], ["light", "Light"]];

export default function ReviewPanel({ aiPeople, people, setPeople, trolleys, setTrolleys, aiTrolleyCount, onRecalculate, busy, error }) {
  const [newLevel, setNewLevel] = useState("full");
  const counts = Object.fromEntries(LEVELS.map(([k]) => [k, trolleys.filter((t) => t.level === k).length]));
  const update = (id, patch) => setTrolleys(trolleys.map((t) => (t.id === id ? { ...t, ...patch } : t)));
  const add = () => setTrolleys([...trolleys, { id: `u${Date.now()}`, level: newLevel, aiLevel: null, added: true }]);
  const remove = (id) => setTrolleys(trolleys.filter((t) => t.id !== id));

  return (
    <section className="card">
      <h3>Review AI Detection</h3>
      <p className="muted">Missed something? Correct the detections below, then recalculate the waiting time.</p>

      <Stepper label="People" value={people} aiValue={aiPeople} onChange={setPeople} />

      <div className="row head">
        <b>Trolleys: {trolleys.length}</b>
        <span className="small muted">AI detected: {aiTrolleyCount}</span>
      </div>
      <ul className="trolleys">
        {trolleys.map((t, i) => {
          const changed = t.added || t.level !== t.aiLevel;
          return (
            <li key={t.id}>
              <span>Trolley {i + 1}</span>
              <select value={t.level} aria-label={`Fullness of trolley ${i + 1}`} onChange={(e) => update(t.id, { level: e.target.value })}>
                {LEVELS.map(([k, l]) => <option key={k} value={k}>{l}</option>)}
              </select>
              <span className={`badge ${changed ? "user" : "ai"}`}>{t.added ? "Added by you" : changed ? "User corrected" : "AI detected"}</span>
              <button className="btn ghost sq danger" aria-label={`Remove trolley ${i + 1}`} onClick={() => remove(t.id)}>×</button>
            </li>
          );
        })}
        {trolleys.length === 0 && <li className="muted">No trolleys. Add one if the AI missed it.</li>}
      </ul>

      <div className="addrow">
        <select value={newLevel} onChange={(e) => setNewLevel(e.target.value)} aria-label="Fullness of new trolley">
          {LEVELS.map(([k, l]) => <option key={k} value={k}>{l}</option>)}
        </select>
        <button className="btn ghost" onClick={add}>+ Add Trolley</button>
      </div>

      <p className="counts">Full: <b>{counts.full}</b> · Half-filled: <b>{counts.half}</b> · Light: <b>{counts.light}</b></p>
      {error && <div className="notice err" role="alert">{error}</div>}
      <button className="btn primary" onClick={() => onRecalculate(counts)} disabled={busy}>
        {busy ? "Recalculating..." : "Recalculate Waiting Time"}
      </button>
    </section>
  );
}
