import { requireUser } from "@/server/auth/session";
import { entries } from "@/server/db";
import { load } from "@/server/runs/load";
import { interval } from "@/server/runs/study";
import Link from "next/link";
export default async function Dashboard() {
  const user = await requireUser();
  const runs = (await entries(user.id)).filter((x) => x.run);
  const last = runs[0];
  const study = await load(last?.run ?? "800");
  return (
    <>
      <h1>Dashboard</h1>
      <p>
        {runs.length} saved synthetic runs · Last saved {last?.touched.slice(0, 10) ?? "never"}
      </p>
      <section className="quick">
        <h2>How well does training at B transfer?</h2>
        <p>Compare routine dense sampling with sparse observations at C.</p>
        <Link className="primary" href="/app/study-matrix">
          New run →
        </Link>
        <p>Choose a precomputed synthetic study.</p>
      </section>
      <h2>Recent studies</h2>
      {runs.slice(0, 5).map((x) => (
        <Link key={x.id} className="row" href={"/app/study-matrix/" + x.run}>
          {x.name} <span>→</span>
        </Link>
      ))}
      <h2>Latest synthetic study · {study.config.n_patients} patients</h2>
      <p>Site B · Paired AUROC drop removed, mean and 95% interval</p>
      <code>
        {interval(study.mitigation.find((x) => x.train === "routine_dense")!.auroc_drop_reduction)}
      </code>
    </>
  );
}
