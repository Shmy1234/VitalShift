"use client";
export default function ErrorPage({ reset }: { reset: () => void }) {
  return (
    <main className="legal">
      <h1>Study unavailable</h1>
      <p>Check the connection and try again.</p>
      <button onClick={reset}>Retry</button>
    </main>
  );
}
