import { cell, names, Selection, Study } from "@/server/runs/study";
export function Matrix({
  data,
  s,
  select,
}: {
  data: Study;
  s: Selection;
  select?: (next: Selection) => void;
}) {
  return (
    <div className="matrix" data-testid="matrix">
      <b>
        Train ↓<br />
        Test →
      </b>
      {names.map((n) => (
        <b key={n} title={n}>
          {n[0]}
        </b>
      ))}
      {names.flatMap((n, train) => [
        <b key={n + "r"}>{n[0]}</b>,
        ...names.map((t, test) => {
          const value = cell(data, { ...s, train, test })[s.metric].mean;
          const active = train === s.train && test === s.test;
          const style = {
            background:
              "color-mix(in srgb, var(--accent) " +
              Math.min(38, Math.max(5, (s.metric === "auroc" ? value - 0.48 : value) * 150)) +
              "%, var(--paper))",
          };
          return select ? (
            <button
              key={n + t}
              style={style}
              aria-label={n + " to " + t + " " + value.toFixed(3)}
              aria-pressed={active}
              onClick={() => select({ ...s, train, test })}
            >
              {value.toFixed(3)}
            </button>
          ) : (
            <span key={n + t} style={style} data-active={active}>
              {value.toFixed(3)}
            </span>
          );
        }),
      ])}
    </div>
  );
}
