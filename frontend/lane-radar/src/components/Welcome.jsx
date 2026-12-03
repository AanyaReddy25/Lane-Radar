import Logo from "./Logo";
export default function Welcome({ onStart }) {
  return (
    <section className="welcome">
      <div className="radar" aria-hidden="true"><i /><i /><i /></div>
      <Logo />
      <h1>Welcome to Lane Radar!</h1>
      <p className="subtitle">Smart Queue Analysis and Checkout Time Estimation</p>
      <p className="lead">
        Lane Radar analyses supermarket checkout images to count people and trolleys, judge how full each trolley is,
        and estimate how long the queue will take, so you can pick the fastest lane.
      </p>
      <button className="btn primary big" onClick={onStart}>Let's Get Started</button>
    </section>
  );
}
