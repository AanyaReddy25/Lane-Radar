import { useState } from "react";
import StatCard from "./StatCard";
import ReviewPanel from "./ReviewPanel";
import Recommendation, { recommend } from "./Recommendation";
import { recalculateWaitingTime } from "../services/api";

// Build an individual trolley list from the AI's per-category counts.
const toTrolleys = (ai) =>
  ["full", "half", "light"].flatMap((lvl) =>
    Array.from({ length: ai[lvl] || 0 }, (_, i) => ({ id: `${lvl}${i}`, level: lvl, aiLevel: lvl, added: false })));

export default function Results({ ai, originalUrl, onNew }) {
  const [people, setPeople] = useState(ai.people ?? 0);
  const [trolleys, setTrolleys] = useState(() => toTrolleys(ai));
  const [corrected, setCorrected] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const recalc = async (c) => {
    setBusy(true); setError("");
    try { setCorrected(await recalculateWaitingTime({ people, full: c.full, half: c.half, light: c.light })); }
    catch (e) { setError(e.message); }
    finally { setBusy(false); }
  };

  const shown = corrected || ai;
  const rec = recommend(shown.waitMinutes);
  const userBadge = corrected && { cls: "user", text: "User corrected" };

  return (
    <section className="page">
      <div className="titlebar">
        <h2>Analysis Results</h2>
        <button className="btn ghost" onClick={onNew}>New Analysis</button>
      </div>

      <Recommendation minutes={shown.waitMinutes} corrected={!!corrected} />
      {corrected && <p className="small muted">AI estimate before corrections: {ai.waitMinutes ?? "—"} min</p>}

      <div className="stats">
        <StatCard label="People detected" value={shown.people} badge={userBadge} />
        <StatCard label="Trolleys detected" value={shown.trolleys} badge={userBadge} />
        <StatCard label="Full trolleys" value={shown.full} badge={userBadge} />
        <StatCard label="Estimated waiting time" value={shown.waitMinutes} unit="min" badge={rec && { cls: rec.cls, text: rec.title }} />
      </div>

      <div className="card breakdown">
        <span>Full: <b>{shown.full ?? "—"}</b></span>
        <span>Half-filled: <b>{shown.half ?? "—"}</b></span>
        <span>Light: <b>{shown.light ?? "—"}</b></span>
        <span>Queue category: <b>{shown.queueCategory ?? ai.queueCategory ?? "—"}</b></span>
      </div>

      <div className="images">
        <figure className="card"><figcaption>Original image</figcaption><img src={originalUrl} alt="Uploaded checkout lane" /></figure>
        <figure className="card">
          <figcaption>AI-annotated image</figcaption>
          {ai.annotatedImage
            ? <img src={ai.annotatedImage} alt="Checkout lane with detected people and trolleys marked" />
            : <div className="notice dev">The backend did not return an annotated image.</div>}
        </figure>
      </div>

      <ReviewPanel aiPeople={ai.people ?? 0} people={people} setPeople={setPeople}
        trolleys={trolleys} setTrolleys={setTrolleys} aiTrolleyCount={ai.trolleys ?? 0}
        onRecalculate={recalc} busy={busy} error={error} />
    </section>
  );
}
