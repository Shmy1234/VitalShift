import { it, expect } from "vitest";
import { cell, interval, selection } from "../src/server/runs/study";
import study from "../data/runs/800.json";
it("selects the requested method and site pair", () => {
  const s = selection({ train: "1", test: "2", metric: "ece", method: "randomized" });
  expect(cell(study, s)).toEqual(
    study.cells.find(
      (c) =>
        c.method === "randomized" && c.train === "routine_dense" && c.test === "routine_sparse",
    ),
  );
});
it("rejects invalid indices and keeps both interval bounds", () => {
  expect(selection({ train: "-1" }).train).toBe(1);
  expect(interval({ mean: 0, low: -0.001, high: 0.025 })).toBe("0.000 (-0.001 to 0.025)");
});
