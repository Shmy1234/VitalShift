"use client";
import { Moon, ArrowRight } from "lucide-react";
import { motion, MotionConfig } from "motion/react";
import { useEffect } from "react";
export function Theme() {
  return (
    <button
      aria-label="Toggle theme"
      onClick={() => {
        const root = document.documentElement;
        const dark =
          (root.dataset.theme ||
            (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")) === "dark";
        root.dataset.theme = dark ? "light" : "dark";
        localStorage.setItem("theme", root.dataset.theme);
      }}
    >
      <Moon size={19} />
    </button>
  );
}
export function Demo({ next = "/app", label = "Try the demo" }: { next?: string; label?: string }) {
  return (
    <form method="post" action={"/api/guest?next=" + encodeURIComponent(next)}>
      <MotionConfig reducedMotion="user">
        <motion.button
          className="primary"
          whileTap={{ scale: 0.97 }}
          transition={{ type: "spring", duration: 0.17 }}
        >
          {label}
          <ArrowRight size={19} />
        </motion.button>
      </MotionConfig>
    </form>
  );
}
export function Register() {
  useEffect(() => {
    if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js");
  }, []);
  return null;
}
