import { useRef, useState } from "react";
import { ACCEPTED_TYPES, MAX_FILE_MB } from "../config";
import { isApiConfigured } from "../services/api";

export default function Upload({ file, previewUrl, onSelect, onAnalyse, error }) {
  const input = useRef(null);
  const [drag, setDrag] = useState(false);
  const [msg, setMsg] = useState("");

  const pick = (f) => {
    if (!f) return;
    if (!ACCEPTED_TYPES.includes(f.type)) { setMsg("Unsupported file type. Upload a JPG, JPEG or PNG image."); return; }
    if (f.size > MAX_FILE_MB * 1024 * 1024) { setMsg(`That image is larger than ${MAX_FILE_MB} MB. Choose a smaller one.`); return; }
    setMsg(""); onSelect(f);
  };
  const submit = () => (file ? onAnalyse() : setMsg("No image selected. Choose or drop a checkout image first."));

  return (
    <section className="page narrow">
      <h2>Analyse a Checkout Lane</h2>
      <p className="muted">Upload a photo of a supermarket checkout lane. Lane Radar will detect people and trolleys and estimate the wait.</p>

      {!isApiConfigured() && (
        <div className="notice dev" role="status">
          <b>Development placeholder:</b> no backend is connected. Set <code>VITE_API_BASE_URL</code> in <code>.env</code> to your FastAPI server.
          Analysis is disabled until then; no sample results are shown.
        </div>
      )}

      <div
        className={`drop ${drag ? "drag" : ""}`}
        onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => { e.preventDefault(); setDrag(false); pick(e.dataTransfer.files[0]); }}
      >
        {previewUrl ? (
          <img src={previewUrl} alt="Selected checkout lane preview" />
        ) : (
          <>
            <svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="#1f8a4c" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
              <path d="M12 16V4m0 0L7 9m5-5 5 5" /><path d="M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3" />
            </svg>
            <p><b>Drag and drop an image here</b></p>
            <p className="muted small">JPG, JPEG or PNG, up to {MAX_FILE_MB} MB</p>
          </>
        )}
        <input ref={input} type="file" accept=".jpg,.jpeg,.png,image/jpeg,image/png" hidden onChange={(e) => { pick(e.target.files[0]); e.target.value = ""; }} />
        <button className="btn ghost" onClick={() => input.current.click()}>{file ? "Choose a different image" : "Browse image"}</button>
        {file && <p className="muted small">{file.name}</p>}
      </div>

      {(msg || error) && <div className="notice err" role="alert">{msg || error}</div>}

      <button className="btn primary big" onClick={submit} disabled={!isApiConfigured()}>Analyse Image</button>
    </section>
  );
}
