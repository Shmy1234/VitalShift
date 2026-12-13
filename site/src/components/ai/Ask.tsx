"use client";
import Link from "next/link";
import Script from "next/script";
import { useState } from "react";
import { usePathname, useSearchParams, useRouter } from "next/navigation";
import { names, selection, query } from "@/server/runs/study";
export function Challenge({ site }: { site: string }) {
  return site ? (
    <>
      <Script
        src="https://challenges.cloudflare.com/turnstile/v0/api.js"
        strategy="afterInteractive"
      />
      <div className="cf-turnstile" data-sitekey={site} />
    </>
  ) : null;
}
export function Ask({ site, runs }: { site: string; runs: { id: string }[] }) {
  const router = useRouter();
  const params = useSearchParams();
  const path = usePathname();
  const [run, setRun] = useState(params.get("run") || path.match(/\/(\d+)$/)?.[1] || "800");
  const [s, set] = useState(selection(Object.fromEntries(params)));
  const [result, show] = useState("");
  const [busy, wait] = useState(false);
  const [citation, cite] = useState("");
  async function submit(form: FormData) {
    wait(true);
    show("");
    cite("/app/intervals/" + run + "?" + query(s));
    try {
      const res = await fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          run,
          params: Object.fromEntries(new URLSearchParams(query(s))),
          question: form.get("question"),
          token: form.get("cf-turnstile-response") ?? "",
        }),
      });
      const reader = res.body?.pipeThrough(new TextDecoderStream()).getReader();
      if (reader)
        while (true) {
          const chunk = await reader.read();
          if (chunk.done) break;
          show((old) => old + chunk.value);
        }
    } catch {
      show("Connection interrupted. Open the saved interval below.");
    } finally {
      wait(false);
      router.refresh();
    }
  }
  return (
    <form action={submit} className="ask">
      <p>
        Ask about one synthetic estimate and its uncertainty. Keep personal data out of your
        question.
      </p>
      <label>
        Training patients{" "}
        <select value={run} onChange={(e) => setRun(e.target.value)}>
          {runs.map((x) => (
            <option key={x.id}>{x.id}</option>
          ))}
        </select>
      </label>
      {(["train", "test"] as const).map((k) => (
        <label key={k}>
          {k === "train" ? "Train" : "Test"}{" "}
          <select value={s[k]} onChange={(e) => set({ ...s, [k]: +e.target.value })}>
            {names.map((n, i) => (
              <option key={n} value={i}>
                {n}
              </option>
            ))}
          </select>
        </label>
      ))}
      <label>
        Training{" "}
        <select value={s.method} onChange={(e) => set({ ...s, method: e.target.value })}>
          <option>standard</option>
          <option>randomized</option>
        </select>
      </label>
      <label>
        Metric{" "}
        <select
          value={s.metric}
          onChange={(e) => set({ ...s, metric: e.target.value === "ece" ? "ece" : "auroc" })}
        >
          <option value="auroc">AUROC</option>
          <option value="ece">ECE</option>
        </select>
      </label>
      <textarea
        name="question"
        aria-label="Question"
        maxLength={700}
        required
        defaultValue="How uncertain is this estimate?"
      />
      <Challenge site={site} />
      <button disabled={busy} className="primary">
        {busy ? "Reading interval…" : "Explain cell"}
      </button>
      <div role="status">{result && <p>{result}</p>}</div>
      {citation && <Link href={citation}>Source · Synthetic cell and 95% interval →</Link>}
    </form>
  );
}
