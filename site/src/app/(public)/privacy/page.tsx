import Link from "next/link";
export default function Page() {
  return (
    <article className="legal">
      <h1>Privacy</h1>
      <p>
        We store your account details, saved studies, session cookies and request counts. We hash IP
        addresses for rate limits. Theme preferences stay on this device. The guest workspace is
        shared and resets nightly. Do not enter real patient information. No analytics.
      </p>
      <Link href="/">Return to VitalShift</Link>
    </article>
  );
}
