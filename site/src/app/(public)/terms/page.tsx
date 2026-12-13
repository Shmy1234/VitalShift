import Link from "next/link";
export default function Page() {
  return (
    <article className="legal">
      <h1>Terms</h1>
      <p>
        All results are synthetic simulations for research and teaching. They provide no clinical
        evidence. Do not use them for patient care. Use your own account for saved work and respect
        the shared demo limits.
      </p>
      <Link href="/">Return to VitalShift</Link>
    </article>
  );
}
