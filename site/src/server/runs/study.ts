import type sample from "../../../data/runs/800.json";
export type Study = typeof sample;
export const policies = ["escalation", "routine_dense", "routine_sparse"] as const;
export const names = ["A escalation", "B routine dense", "C routine sparse"];
export const features = {
  "study-matrix": "Study matrix",
  "explore-trajectories": "Explore trajectories",
  intervals: "Intervals",
  methods: "Methods",
};
export type Query = Record<string, string | undefined>;
export function selection(q: Query) {
  const index = (s: string | undefined, f: number) => (s && /^[012]$/.test(s) ? Number(s) : f);
  return {
    train: index(q.train, 1),
    test: index(q.test, 2),
    method: q.method === "randomized" ? "randomized" : "standard",
    metric: q.metric === "ece" ? ("ece" as const) : ("auroc" as const),
  };
}
export type Selection = ReturnType<typeof selection>;
export function cell(d: Study, s: Selection) {
  const c = d.cells.find(
    (c) => c.train === policies[s.train] && c.test === policies[s.test] && c.method === s.method,
  );
  if (!c) throw Error("Missing synthetic result");
  return c;
}
export function interval(i: { mean: number; low: number; high: number }) {
  return i.mean.toFixed(3) + " (" + i.low.toFixed(3) + " to " + i.high.toFixed(3) + ")";
}
export function query(s: Selection) {
  return new URLSearchParams({ ...s, train: String(s.train), test: String(s.test) }).toString();
}
