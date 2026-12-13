"use client";
import { useEffect, useState } from "react";
import { Study, names, policies } from "@/server/runs/study";
export function Explorer({ data }: { data: Study }) {
  const patients = data.explorer.patients;
  const [index, setIndex] = useState(0);
  const [policy, setPolicy] = useState(0);
  const patient = patients[index];
  const end = patient.latent.length - 1;
  const [hour, setHour] = useState(end);
  const [playing, play] = useState(false);
  useEffect(() => {
    if (!playing) return;
    const timer = setInterval(() => setHour((h) => Math.min(h + 1, end)), 350);
    return () => clearInterval(timer);
  }, [playing, end]);
  useEffect(() => {
    if (hour === end && playing) {
      const timer = setTimeout(() => play(false), 0);
      return () => clearTimeout(timer);
    }
  }, [hour, end, playing]);
  const y = (v: number) => 100 - (75 * v) / Math.max(1, ...patient.latent.map(Math.abs));
  return (
    <>
      <div className="bar">
        <label>
          Synthetic patient{" "}
          <select value={index} onChange={(e) => setIndex(+e.target.value)}>
            {patients.map((_, i) => (
              <option key={i} value={i}>
                {i + 1}
              </option>
            ))}
          </select>
        </label>
        <label>
          Policy{" "}
          <select value={policy} onChange={(e) => setPolicy(+e.target.value)}>
            {names.map((n, i) => (
              <option value={i} key={n}>
                {n}
              </option>
            ))}
          </select>
        </label>
      </div>
      <h2>Hidden severity over time</h2>
      <p>
        Each dot marks a measurement. Both schedules use the same synthetic trajectory and random
        draws.
      </p>
      <svg
        viewBox={"0 0 " + (end * 15 + 10) + " 330"}
        role="img"
        aria-label="Synthetic severity and measurement schedules, three signal rows per policy"
      >
        <path d={"M5 100h" + end * 15} stroke="var(--line)" />
        <polyline
          points={patient.latent
            .slice(0, hour + 1)
            .map((v, i) => [5 + i * 15, y(v)].join(","))
            .join(" ")}
          fill="none"
          stroke="var(--accent)"
          strokeWidth="3"
        />
        {[policy, 2].map((p, j) => (
          <g key={j} fill={j ? "currentColor" : "var(--accent)"}>
            <text x="5" y={192 + j * 75}>
              {names[p]}
            </text>
            {patient.masks[policies[p]]
              .slice(0, hour + 1)
              .map((signals, i) =>
                signals.map((yes, k) =>
                  yes ? (
                    <circle key={i + "-" + k} cx={5 + i * 15} cy={208 + j * 75 + k * 14} r="4" />
                  ) : null,
                ),
              )}
          </g>
        ))}
        <path d={"M" + (5 + hour * 15) + " 10v310"} stroke="currentColor" strokeDasharray="4 5" />
      </svg>
      <div className="bar">
        <button
          onClick={() => {
            if (hour === end) setHour(0);
            play(!playing);
          }}
        >
          {playing ? "Pause" : "Play"}
        </button>
        <label>
          Hour {hour}
          <input
            type="range"
            min={0}
            max={end}
            value={hour}
            onChange={(e) => {
              play(false);
              setHour(+e.target.value);
            }}
          />
        </label>
      </div>
      {[policy, 2].map((p, i) => (
        <p key={i}>
          {names[p]} ·{" "}
          {
            patient.masks[policies[p]]
              .slice(0, hour + 1)
              .flat()
              .filter(Boolean).length
          }{" "}
          synthetic measurements
        </p>
      ))}
    </>
  );
}
