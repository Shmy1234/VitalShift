"use client";
import { useState } from "react";
import { ArrowLeft, ArrowRight } from "lucide-react";
import { Demo } from "../brand/Controls";
import Image from "next/image";
import { cell, selection, query, names } from "@/server/runs/study";
import data from "../../../data/runs/800.json";
export function Cases() {
  const [i, set] = useState(0);
  const s = selection({ train: String([1, 0, 2][i]), test: String([2, 1, 0][i]) });
  return (
    <section className="cases" aria-label="Study examples">
      <div aria-live="polite">
        <div className="bar">
          <button aria-label="Previous example" onClick={() => set((i + 2) % 3)}>
            <ArrowLeft />
          </button>
          <button aria-label="Next example" onClick={() => set((i + 1) % 3)}>
            <ArrowRight />
          </button>
          <span>Synthetic study · {data.config.n_patients} patients per training site</span>
        </div>
        <h2>
          {
            [
              "From dense to sparse sampling",
              "From escalation to routine checks",
              "From sparse checks to escalation",
            ][i]
          }
        </h2>
        <p>
          Trained at {names[s.train][0]} and tested at {names[s.test][0]}, the standard model scored{" "}
          {cell(data, s).auroc.mean.toFixed(3)} mean AUROC.
        </p>
        <Demo label="Open in demo" next={"/app/study-matrix/800?" + query(s)} />
      </div>
      <div>
        <Image
          className="case-shot"
          unoptimized
          width={540}
          height={345}
          src={"/brand/case-" + i + ".png"}
          alt={
            "Synthetic AUROC matrix with " + names[s.train] + " to " + names[s.test] + " selected"
          }
        />
        <p>Standard training · Synthetic AUROC</p>
      </div>
    </section>
  );
}
