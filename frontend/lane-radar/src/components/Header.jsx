import Logo from "./Logo";
export default function Header({ page, hasResults, onNavigate }) {
  const active = page === "loading" ? "upload" : page;
  return (
    <header className="header">
      <button className="plain" onClick={() => onNavigate("home")}><Logo /></button>
      <nav className="nav" aria-label="Main">
        <button className={active === "home" ? "on" : ""} onClick={() => onNavigate("home")}>Home</button>
        <button className={active === "upload" ? "on" : ""} onClick={() => onNavigate("upload")}>New Analysis</button>
        <button className={active === "results" ? "on" : ""} disabled={!hasResults} onClick={() => onNavigate("results")}>Results</button>
      </nav>
    </header>
  );
}
