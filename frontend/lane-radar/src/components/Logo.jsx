export default function Logo() {
  return (
    <span className="logo" aria-label="Lane Radar">
      <svg width="28" height="28" viewBox="0 0 32 32" fill="none" aria-hidden="true">
        <circle cx="16" cy="16" r="14" stroke="#1f8a4c" strokeWidth="2.5" />
        <circle cx="16" cy="16" r="8" stroke="#1f8a4c" strokeWidth="2" opacity=".55" />
        <path d="M16 16 L26 9" stroke="#0b3d24" strokeWidth="2.5" strokeLinecap="round" />
        <circle cx="16" cy="16" r="2.5" fill="#0b3d24" />
      </svg>
      Lane Radar
    </span>
  );
}
