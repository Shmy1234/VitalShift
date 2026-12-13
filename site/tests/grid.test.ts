import { it, expect } from "vitest";
import small from "../data/runs/400.json";
import standard from "../data/runs/800.json";
import large from "../data/runs/1200.json";
import { cell, selection, query, policies, interval } from "../src/server/runs/study";
import { evidence } from "../src/server/ai/answer";
for (const study of [small, standard, large]) {
  it(
    "links every synthetic interval in " + study.config.n_patients + " back to its matrix cell",
    () => {
      expect(study.label).toBe("simulated");
      expect(study.leakage.every((x) => x.passed)).toBe(true);
      expect(study.cells).toHaveLength(policies.length ** 2 * study.methods.length);
      for (const row of study.cells)
        for (const metric of ["auroc", "ece"]) {
          const s = selection({
            train: String(policies.findIndex((p) => p === row.train)),
            test: String(policies.findIndex((p) => p === row.test)),
            method: row.method,
            metric,
          });
          const linked = selection(Object.fromEntries(new URLSearchParams(query(s))));
          expect(cell(study, linked)).toEqual(row);
          expect(evidence(study, linked)).toContain(interval(row[s.metric]));
        }
    },
  );
  it("keeps measurement masks on the original clock for " + study.config.n_patients, () => {
    for (const patient of study.explorer.patients)
      for (const policy of policies) {
        expect(patient.masks[policy]).toHaveLength(patient.latent.length);
        expect(patient.masks[policy].every((signals) => signals.length === 3)).toBe(true);
      }
  });
}
