import { useState, useEffect } from "react";
import Header from "./components/Header";
import Welcome from "./components/Welcome";
import Upload from "./components/Upload";
import Loading from "./components/Loading";
import Results from "./components/Results";
import { analyseImage } from "./services/api";

export default function App() {
  const [page, setPage] = useState("home"); // home | upload | loading | results
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [ai, setAi] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => () => previewUrl && URL.revokeObjectURL(previewUrl), [previewUrl]);

  const selectFile = (f) => {
    setFile(f);
    setPreviewUrl(f ? URL.createObjectURL(f) : null);
  };

  const newAnalysis = () => { selectFile(null); setAi(null); setError(""); setPage("upload"); };

  const analyse = async () => {
    setError(""); setPage("loading");
    try { setAi(await analyseImage(file)); setPage("results"); }
    catch (e) { setError(e.message); setPage("upload"); }
  };

  return (
    <div className="app">
      <Header page={page} hasResults={!!ai} onNavigate={(p) => (p === "upload" ? newAnalysis() : setPage(p))} />
      <main className="main">
        {page === "home" && <Welcome onStart={() => setPage("upload")} />}
        {page === "upload" && <Upload file={file} previewUrl={previewUrl} onSelect={selectFile} onAnalyse={analyse} error={error} />}
        {page === "loading" && <Loading />}
        {page === "results" && ai && <Results ai={ai} originalUrl={previewUrl} onNew={newAnalysis} />}
      </main>
    </div>
  );
}
