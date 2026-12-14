"use client";
import { useEffect, useRef, useState } from "react";
function calm() {
  return matchMedia("(prefers-reduced-motion: reduce)").matches;
}
export function Reveal({
  children,
  className = "",
  as: Tag = "div",
  label,
}: {
  children: React.ReactNode;
  className?: string;
  as?: "div" | "section";
  label?: string;
}) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    if (calm()) return el.classList.add("shown");
    const watcher = new IntersectionObserver(
      ([entry]) => {
        if (!entry.isIntersecting) return;
        el.classList.add("shown");
        watcher.disconnect();
      },
      { threshold: 0.15 },
    );
    watcher.observe(el);
    return () => watcher.disconnect();
  }, []);
  return (
    <Tag ref={ref} className={"reveal " + className} aria-label={label}>
      {children}
    </Tag>
  );
}
export function Count({ value }: { value: string }) {
  const [text, setText] = useState(value);
  const ref = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    const el = ref.current;
    if (!el || calm()) return;
    const parts = value.split(/(\d+(?:\.\d+)?)/);
    let frame = 0;
    const watcher = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      watcher.disconnect();
      const start = performance.now();
      function tick(now: number) {
        const t = Math.min((now - start) / 1100, 1);
        const k = 1 - Math.pow(1 - t, 3);
        setText(
          parts
            .map((p, i) => (i % 2 ? (Number(p) * k).toFixed(p.split(".")[1]?.length ?? 0) : p))
            .join(""),
        );
        if (t < 1) frame = requestAnimationFrame(tick);
      }
      frame = requestAnimationFrame(tick);
    });
    watcher.observe(el);
    return () => {
      watcher.disconnect();
      cancelAnimationFrame(frame);
    };
  }, [value]);
  return (
    <span ref={ref}>
      <span className="sr-only">{value}</span>
      <span aria-hidden="true">{text}</span>
    </span>
  );
}
