"use client";
import { useOptimistic, useState, useTransition } from "react";
import Link from "next/link";
import { Folder, ChartNoAxesCombined, Star } from "lucide-react";
import { update } from "@/server/runs/library";
import type { Entry } from "@/server/db";
export function Library({
  items,
  parent,
  guest,
  runs,
}: {
  items: Entry[];
  parent: string | null;
  guest: boolean;
  runs: { id: string }[];
}) {
  const [list, setList] = useOptimistic(items);
  const [grid, setGrid] = useState(true);
  const [recent, setRecent] = useState(false);
  const [message, setMessage] = useState("");
  const [busy, start] = useTransition();
  const [selected, select] = useState("");
  const folders = list.filter((x) => !x.run);
  function path(id: string | null) {
    const trail: Entry[] = [];
    let folder = folders.find((x) => x.id === id);
    while (folder && !trail.includes(folder)) {
      trail.unshift(folder);
      const next = folder.parent;
      folder = folders.find((x) => x.id === next);
    }
    return trail;
  }
  function save(input: Parameters<typeof update>[0]) {
    start(async () => {
      setMessage("");
      if (input.id) setList(list.map((e) => (e.id === input.id ? { ...e, ...input } : e)));
      try {
        await update(input);
        setMessage("Saved in Library.");
      } catch {
        setMessage("Could not save. Check the name or destination and retry.");
      }
    });
  }
  function move(id: string, target: string | null) {
    if (!guest && list.some((x) => x.id === id) && !path(target).some((x) => x.id === id))
      save({ id, parent: target });
  }
  const visible = list.filter((e) => (recent ? e.run : e.parent === parent));
  return (
    <>
      <h1>Library</h1>
      <nav className="tabs">
        <Link
          onDragOver={(e) => e.preventDefault()}
          onDrop={(e) => move(e.dataTransfer.getData("text/plain"), null)}
          href="/app/library"
        >
          All studies
        </Link>
        {path(parent).map((x) => (
          <Link key={x.id} href={"/app/library/" + x.id}>
            / {x.name}
          </Link>
        ))}
      </nav>
      <div className="bar">
        <button aria-pressed={recent} onClick={() => setRecent(!recent)}>
          Recent
        </button>
        <button onClick={() => setGrid(!grid)}>{grid ? "List view" : "Grid view"}</button>
        {guest ? (
          <p>Read-only demo · Create an account to organize copies.</p>
        ) : (
          <form action={(form) => save({ name: String(form.get("name")), parent })}>
            <input
              name="name"
              required
              maxLength={90}
              aria-label="Folder name"
              placeholder="Folder name"
            />
            <button disabled={busy}>New folder</button>
          </form>
        )}
      </div>
      {!guest && (
        <form
          className="bar"
          action={(form) => {
            const run = String(form.get("run"));
            save({ name: "Synthetic study · " + run + " patients", run, parent });
          }}
        >
          <label>
            Precomputed study{" "}
            <select name="run">
              {runs.map((r) => (
                <option key={r.id} value={r.id}>
                  {r.id} patients
                </option>
              ))}
            </select>
          </label>
          <button className="primary" disabled={busy}>
            Save run here
          </button>
        </form>
      )}
      <p role="status">{message}</p>
      <div className={grid ? "tiles" : "list"}>
        {visible.map((e) => (
          <section
            key={e.id}
            draggable={!guest}
            onDragStart={(ev) => ev.dataTransfer.setData("text/plain", e.id)}
            onDragOver={(ev) => {
              if (!e.run) ev.preventDefault();
            }}
            onDrop={(ev) => {
              if (!e.run) move(ev.dataTransfer.getData("text/plain"), e.id);
            }}
          >
            <Link
              className="entry"
              href={e.run ? "/app/study-matrix/" + e.run : "/app/library/" + e.id}
            >
              {e.run ? <ChartNoAxesCombined /> : <Folder />}
              {e.name}
            </Link>
            {guest ? (
              e.run && <Link href={"/sign-up?copy=" + e.run}>Duplicate to my workspace</Link>
            ) : (
              <>
                <div className="bar">
                  <button
                    aria-label={"Star " + e.name}
                    aria-pressed={e.starred}
                    onClick={() => save({ id: e.id, starred: !e.starred })}
                  >
                    <Star fill={e.starred ? "currentColor" : "none"} />
                  </button>
                  <button
                    aria-pressed={selected === e.id}
                    onClick={() => select(selected === e.id ? "" : e.id)}
                  >
                    Organize
                  </button>
                </div>
                {selected === e.id && (
                  <form action={(form) => save({ id: e.id, name: String(form.get("name")) })}>
                    <input
                      aria-label="New name"
                      name="name"
                      maxLength={90}
                      required
                      defaultValue={e.name}
                    />
                    <button>Rename</button>
                    <label>
                      Move to{" "}
                      <select
                        value={e.parent ?? ""}
                        onChange={(ev) => move(e.id, ev.target.value || null)}
                      >
                        <option value="">Library</option>
                        {folders
                          .filter((f) => !path(f.id).includes(e))
                          .map((f) => (
                            <option key={f.id} value={f.id}>
                              {path(f.id)
                                .map((a) => a.name)
                                .join(" / ")}
                            </option>
                          ))}
                      </select>
                    </label>
                  </form>
                )}
              </>
            )}
          </section>
        ))}
      </div>
      {!visible.length && (
        <p>
          No studies here yet. Open <Link href="/app/study-matrix">Study matrix</Link> or return to{" "}
          <Link href="/app/library">Library</Link>.
        </p>
      )}
    </>
  );
}
