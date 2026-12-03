export default function Loading() {
  return (
    <section className="page loading" role="status" aria-live="polite">
      <div className="spinner" aria-hidden="true" />
      <h2>Analysing your checkout lane...</h2>
      <p className="muted">Detecting people, trolleys and trolley fullness.</p>
    </section>
  );
}
