import Link from "next/link";
export default function Page() {
  return (
    <article className="legal">
      <h1>About Ask AI</h1>
      <p>
        Ask about one synthetic matrix cell. When enabled, OpenAI receives your question, the
        selected policies, training method, patient count, metric, seed count and interval. Answers
        may be wrong. Check the cited interval. Without a key, a saved explanation is available.
        Daily limits are 20 questions per account and 50 shared by guests by default.
      </p>
      <Link href="/">Return to VitalShift</Link>
    </article>
  );
}
