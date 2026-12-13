import Link from "next/link";
export default function Page() {
  return (
    <article className="legal">
      <h1>Download VitalShift</h1>
      <p>
        The release archive holds the offline dashboard, the labelled JSON
        results and a manifest with SHA-256 hashes for both, plus the license
        and offline instructions.
      </p>
      <p>
        <a href="https://github.com/Shmy1234/VitalShift/releases/latest">
          Get the latest release
        </a>
      </p>
      <p>
        Open the dashboard in any browser. To rerun the study, use the Python
        3.11+ pipeline in the repository. All results are simulated and for
        research use only.
      </p>
      <Link href="/">Return to VitalShift</Link>
    </article>
  );
}
