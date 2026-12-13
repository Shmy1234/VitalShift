"use client";
import { useRouter } from "next/navigation";
export function Picker({
  runs,
  id,
  feature,
}: {
  runs: { id: string }[];
  id: string;
  feature: string;
}) {
  const router = useRouter();
  return (
    <div className="bar">
      <label>
        Precomputed synthetic run{" "}
        <select
          value={id}
          onChange={(e) => router.push("/app/" + feature + "/" + e.target.value + location.search)}
        >
          {runs.map((r) => (
            <option key={r.id} value={r.id}>
              {r.id} patients per training site
            </option>
          ))}
        </select>
      </label>
      <a href="https://github.com/Shmy1234/VitalShift#60-second-interactive-demo">
        Other settings via Python ↗
      </a>
    </div>
  );
}
