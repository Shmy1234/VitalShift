"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  cell,
  interval,
  names,
  policies,
  query,
  features,
  Selection,
  Study,
} from "@/server/runs/study";
import { Matrix } from "./Matrix";
import { Explorer } from "./Explorer";
type Props = { data: Study; s: Selection };
function Curve({ data, s }: Props) {
  const c = cell(data, s);
  const roc = s.metric === "auroc";
  const points = roc
    ? c.roc_tpr.map((v, i) => [data.roc_grid[i], v])
    : c.calibration
        .filter((x) => x.count && x.mean_prediction !== null && x.observed_rate !== null)
        .map((x) => [Number(x.mean_prediction), Number(x.observed_rate)]);
  return (
    <details>
      <summary>Inspect {roc ? "ROC" : "calibration"} curve</summary>
      <svg
        viewBox="-15 -10 225 230"
        className="curve"
        role="img"
        aria-label={
          roc
            ? "Synthetic true positive rate by false positive rate"
            : "Synthetic observed rate by predicted probability"
        }
      >
        <path
          d="M0 0V200H200M0 200L200 0"
          stroke="currentColor"
          fill="none"
          strokeDasharray="3 3"
        />
        {roc ? (
          <polyline
            points={points.map(([x, y]) => x * 200 + "," + (1 - y) * 200).join(" ")}
            stroke="var(--accent)"
            strokeWidth="3"
            fill="none"
          />
        ) : (
          points.map(([x, y]) => (
            <circle key={x} cx={x * 200} cy={(1 - y) * 200} r="4" fill="var(--accent)" />
          ))
        )}
        <text x="-12" y="210">
          0
        </text>
        <text x="-12" y="7">
          1
        </text>
        <text x="193" y="214">
          1
        </text>
      </svg>
      <p>
        {roc
          ? "False positive rate (x), true positive rate (y)"
          : "Mean prediction (x), observed rate (y). Empty bins omitted."}
      </p>
    </details>
  );
}
function Evidence({ data, s }: Props) {
  const result = cell(data, s)[s.metric];
  const m = data.mitigation.find((x) => x.train === policies[s.train]);
  return (
    <section className="evidence" aria-live="polite">
      <h2>
        {names[s.train][0]} → {names[s.test][0]} · {s.metric.toUpperCase()}
      </h2>
      <p>Synthetic · {s.method} training</p>
      <strong className="measure">{result.mean.toFixed(3)}</strong>
      <p>
        95% bootstrap interval <br />
        <code>
          {result.low.toFixed(3)} to {result.high.toFixed(3)}
        </code>
      </p>
      <p>
        {s.metric === "auroc"
          ? "Higher AUROC means better discrimination."
          : "Lower ECE means less calibration error."}{" "}
        The interval reflects variation across seeds.
      </p>
      <Curve data={data} s={s} />
      {m && (
        <>
          <h3>Across external sites</h3>
          <p>
            Paired {s.metric === "auroc" ? "AUROC drop" : "ECE rise"} removed by randomization,
            synthetic mean and 95% interval
          </p>
          <code>
            {interval(s.metric === "auroc" ? m.auroc_drop_reduction : m.ece_rise_reduction)}
          </code>
        </>
      )}
    </section>
  );
}
function Methods({ data }: { data: Study }) {
  const c = data.config;
  return (
    <article>
      <h2>Same physiology, different schedules</h2>
      <p>
        We split {c.n_patients} synthetic patients by identity at the training site and test on{" "}
        {c.n_test_patients} new patients per external site. Each trial uses a new seed (
        {data.seeds.join(", ")}).
      </p>
      <p>
        Logistic regression predicts onset within {c.horizon} hours at hours{" "}
        {c.prediction_times.join(", ")}. Features use only earlier and current measurements.
        Randomized training reobserves each training patient under {c.n_random_policies} sampled
        policies.
      </p>
      <h2>Reading transfer</h2>
      <p>
        AUROC drop subtracts mean external discrimination from in-site discrimination. ECE rise
        subtracts in-site calibration error from mean external error. A negative drop can reflect a
        weak starting point. We bootstrap across trials and pair methods within seed before
        estimating reductions. An interval spanning zero leaves the direction uncertain.
      </p>
      <h2>Leakage checks</h2>
      {data.leakage.map((x) => (
        <p key={x.name}>
          {x.passed ? "Passed" : "Failed"} · {x.detail}
        </p>
      ))}
      <a
        href={"data:application/json;charset=utf-8," + encodeURIComponent(JSON.stringify(data))}
        download="synthetic-study.json"
      >
        Download synthetic study JSON
      </a>
    </article>
  );
}
export function Research({ data, s, feature }: Props & { feature: keyof typeof features }) {
  const router = useRouter();
  const id = data.config.n_patients;
  function select(next: Selection) {
    router.replace("/app/" + feature + "/" + id + "?" + query(next), { scroll: false });
  }
  return (
    <>
      <nav className="tabs">
        {Object.entries(features).map(([key, name]) => (
          <Link
            key={key}
            href={"/app/" + key + "/" + id + "?" + query(s)}
            aria-current={key === feature ? "page" : undefined}
          >
            {name}
          </Link>
        ))}
      </nav>
      {feature === "methods" ? (
        <Methods data={data} />
      ) : feature === "explore-trajectories" ? (
        <Explorer data={data} />
      ) : (
        <>
          <div className="bar">
            <label>
              Metric{" "}
              <select
                value={s.metric}
                onChange={(e) =>
                  select({ ...s, metric: e.target.value === "ece" ? "ece" : "auroc" })
                }
              >
                <option value="auroc">AUROC</option>
                <option value="ece">ECE</option>
              </select>
            </label>
            <label>
              Training{" "}
              <select value={s.method} onChange={(e) => select({ ...s, method: e.target.value })}>
                <option value="standard">Standard</option>
                <option value="randomized">Randomized</option>
              </select>
            </label>
          </div>
          <div className="split">
            <section>
              <h2>
                {feature === "intervals"
                  ? "Synthetic means and 95% intervals"
                  : "Train by test site"}
              </h2>
              {feature === "intervals" ? (
                <div>
                  {names.flatMap((n, train) =>
                    names.map((t, test) => (
                      <button
                        className="row"
                        key={n + t}
                        aria-pressed={s.train === train && s.test === test}
                        onClick={() => select({ ...s, train, test })}
                      >
                        {n[0]} → {t[0]}{" "}
                        <code>{interval(cell(data, { ...s, train, test })[s.metric])}</code>
                      </button>
                    )),
                  )}
                </div>
              ) : (
                <Matrix data={data} s={s} select={select} />
              )}
              <p>{names.join(" · ")}</p>
              <Link href={"/app/ask?run=" + id + "&" + query(s)}>Ask about this cell →</Link>
            </section>
            <Evidence data={data} s={s} />
          </div>
        </>
      )}
    </>
  );
}
