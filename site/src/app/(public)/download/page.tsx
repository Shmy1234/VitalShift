import Link from "next/link";
export default function Page() {
  return (
    <article className="legal">
      <h1>Download VitalShift</h1>
      <p>
        VitalShift ships as a reproducible Python package. The release archive holds the seeded
        synthetic study pipeline, its labelled JSON results and the offline dashboard, with SHA-256
        checksums for every file.
      </p>
      <p>
        <a href="https://github.com/Shmy1234/VitalShift/releases/latest">Get the latest release</a>
      </p>
      <p>
        Run it with Python 3.11 or newer. All results are simulated and for research use only.
      </p>
      <Link href="/">Return to VitalShift</Link>
    </article>
  );
}
