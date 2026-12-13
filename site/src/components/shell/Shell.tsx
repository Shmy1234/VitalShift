"use client";
import { useEffect, useRef, useState } from "react";
import { usePathname, useSearchParams, useRouter } from "next/navigation";
import Link from "next/link";
import { Menu, Search, X } from "lucide-react";
import { Brand } from "../brand/Brand";
import { Theme } from "../brand/Controls";
import { features } from "@/server/runs/study";
import { Ask } from "../ai/Ask";
const links = Object.entries({
  "": "Dashboard",
  library: "Library",
  ...features,
  ask: "Ask AI",
  settings: "Settings",
});
export function Shell({
  children,
  site,
  guest,
  runs,
  left,
}: {
  children: React.ReactNode;
  site: string;
  guest: boolean;
  runs: { id: string }[];
  left: number;
}) {
  const router = useRouter();
  const path = usePathname();
  const params = useSearchParams();
  const [collapsed, toggle] = useState(false);
  const [filter, search] = useState("");
  const panel = useRef<HTMLDialogElement>(null),
    palette = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    function keys(e: KeyboardEvent) {
      if (e.ctrlKey || e.metaKey) {
        const dialog = e.key === "j" ? panel.current : e.key === "k" ? palette.current : null;
        if (dialog) {
          e.preventDefault();
          if (dialog.open) dialog.close();
          else dialog.showModal();
        }
      }
    }
    document.addEventListener("keydown", keys);
    return () => document.removeEventListener("keydown", keys);
  }, []);
  function navigation(term: string) {
    return links
      .filter(([, name]) => name.toLowerCase().includes(term.toLowerCase()))
      .map(([k, name]) => (
        <Link
          key={k}
          aria-current={(path.split("/")[2] || "") === k ? "page" : undefined}
          onClick={() => {
            palette.current?.close();
            if (matchMedia("(max-width: 800px)").matches) toggle(false);
          }}
          href={k ? "/app/" + k : "/app"}
        >
          {name}
        </Link>
      ));
  }
  return (
    <div className={"shell " + (collapsed ? "flip" : "")}>
      <header>
        <div className="bar">
          <button aria-label="Toggle sidebar" onClick={() => toggle(!collapsed)}>
            <Menu />
          </button>
          <Brand />
        </div>
        <nav>
          <button aria-label="Search pages Ctrl K" onClick={() => palette.current?.showModal()}>
            <Search size={18} />
          </button>
          <Theme />
          <button onClick={() => panel.current?.showModal()}>Ask</button>
        </nav>
      </header>
      <aside>
        <nav>{navigation("")}</nav>
        <p>{left} questions left today</p>
        {guest && <Link href="/sign-up">Create account</Link>}
        <button
          onClick={async () => {
            await fetch("/api/auth/sign-out", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: "{}",
            });
            router.replace("/");
            router.refresh();
          }}
        >
          Sign out
        </button>
      </aside>
      <main>
        <div className="notice">Synthetic data · Research only{guest ? " · Guest demo" : ""}</div>
        {children}
      </main>
      <dialog ref={panel} className="panel" aria-label="Ask about a cell">
        <button aria-label="Close" onClick={() => panel.current?.close()}>
          <X />
        </button>
        <h2>Ask AI</h2>
        <div
          onClick={(e) => {
            if ((e.target as Element).closest("a")) panel.current?.close();
          }}
        >
          <Ask key={path + params.toString()} site={site} runs={runs} />
        </div>
      </dialog>
      <dialog ref={palette} aria-label="Find a page">
        <button onClick={() => palette.current?.close()}>Close</button>
        <input
          aria-label="Search pages"
          placeholder="Search pages"
          value={filter}
          onChange={(e) => search(e.target.value)}
        />
        <nav>{navigation(filter)}</nav>
      </dialog>
    </div>
  );
}
