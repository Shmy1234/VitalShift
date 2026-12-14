"use client";
import { useEffect, useRef } from "react";
const pulse =
  "M0 377Q130 373 210 390T390 390L429 389L448 372L464 410L485 322L508 434L529 382L545 390Q695 388 780 373T955 362L985 361L998 344L1012 382L1035 268L1057 410L1079 348L1097 364Q1290 407 1440 372";
export function Hills({ still = false }: { still?: boolean }) {
  const ref = useRef<SVGSVGElement>(null);
  useEffect(() => {
    const el = ref.current;
    if (!el || still || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    function scroll() {
      el?.style.setProperty("--scroll", Math.min(scrollY, 700) * 0.12 + "px");
    }
    const watcher = new IntersectionObserver(([entry]) => {
      el.classList.toggle("moving", entry.isIntersecting);
      if (entry.isIntersecting) window.addEventListener("scroll", scroll, { passive: true });
      else window.removeEventListener("scroll", scroll);
    });
    watcher.observe(el);
    return () => {
      watcher.disconnect();
      window.removeEventListener("scroll", scroll);
    };
  }, [still]);
  return (
    <svg
      ref={ref}
      className="hills"
      aria-hidden="true"
      viewBox="0 0 1440 530"
      preserveAspectRatio="none"
    >
      <defs>
        <path id="fir" d="M0 0l-7 19 4-2-8 15 6-2-10 17 13-3v9h4v-9l13 3-10-17 6 2-8-15 4 2z" />
      </defs>
      <g style={{ transform: "translateY(var(--scroll,0px))" }}>
        <circle cx="1172" cy="204" r="78" fill="var(--sun)" />
        <path
          d="M0 217Q110 149 253 229T490 306Q640 344 842 292T1138 219Q1280 165 1440 222V530H0"
          fill="var(--far)"
        />
        <path
          d="M0 237C244 189 312 413 624 350S1037 326 1242 246Q1340 192 1440 183V530H0"
          fill="var(--mid)"
        />
        <path
          d="M154 147q12-3 21 8 5-10 20-11m35 24q8-3 14 5 6-7 13-7m1045-62q11-5 20 5 6-10 17-10"
          fill="none"
          stroke="var(--muted)"
          strokeWidth="2"
        />
      </g>
      <path
        fill="var(--near)"
        d="M0 264C193 253 330 411 564 387S889 282 1073 315 1313 334 1440 247V530H0"
      />
      <path
        fill="var(--ridge)"
        d="M0 314C215 309 324 447 590 412S894 344 1105 395 1326 330 1440 322V530H0"
      />
      <use href="#fir" x="88" y="344" fill="var(--front)" />
      <path d={pulse} stroke="#bcefe5" strokeWidth="2.5" fill="none" />
      <path
        className="trace"
        d={pulse}
        stroke="white"
        strokeWidth="4"
        strokeDasharray="90 1800"
        fill="none"
      />
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <circle
          key={i}
          className="sample"
          r="5"
          style={{
            offsetPath: "path('" + pulse + "')",
            animationDelay: -i * (i % 2 ? 2.6 : 1.4) + "s",
          }}
        />
      ))}
      <g fill="var(--front)">
        <path d="M0 362Q120 360 238 416C570 567 808 405 1030 434S1274 396 1440 386V530H0" />
        {Array.from({ length: 82 }, (_, i) => {
          const x = (i * 79) % 340;
          const scale = 0.22 + ((i * 31) % 23) / 29;
          return (
            <use
              key={i}
              href="#fir"
              transform={
                "translate(" +
                (i % 2 ? 1440 - x : x) +
                " " +
                ((i % 2 ? 400 : 366) + x * 0.31 - 45 * scale) +
                ") scale(" +
                scale +
                ")"
              }
            />
          );
        })}
      </g>
      <path fill="var(--bg)" d="M0 471Q320 529 692 490T1440 463V530H0" />
    </svg>
  );
}
