"use client";
import { useState } from "react";
import Link from "next/link";
import { Challenge } from "../ai/Ask";
export function Access({
  signup,
  providers,
  site,
}: {
  signup: boolean;
  providers: string[];
  site: string;
}) {
  const [error, set] = useState("");
  const [attempt, setAttempt] = useState(0);
  async function send(path: string, body: object, token = "") {
    set("");
    try {
      const res = await fetch("/api/auth/" + path, {
        method: "POST",
        headers: { "Content-Type": "application/json", "x-challenge": token },
        body: JSON.stringify(body),
      });
      const data = await res.json();
      if (!res.ok) {
        set(data.message || "Check your details and try again.");
        setAttempt((n) => n + 1);
        return;
      }
      const run = new URLSearchParams(location.search).get("copy");
      location.assign(data.url || (run && /^\d+$/.test(run) ? "/app/study-matrix/" + run : "/app"));
    } catch {
      set("Could not connect. Please retry.");
      setAttempt((n) => n + 1);
    }
  }
  return (
    <>
      {providers.map((provider) => (
        <button
          key={provider}
          onClick={() => send("sign-in/social", { provider, callbackURL: "/app" })}
        >
          Continue with {provider === "github" ? "GitHub" : "Google"}
        </button>
      ))}
      <form
        className="fields"
        onSubmit={(e) => {
          e.preventDefault();
          const form = new FormData(e.currentTarget);
          send(
            signup ? "sign-up/email" : "sign-in/email",
            Object.fromEntries(form),
            String(form.get("cf-turnstile-response") ?? ""),
          );
        }}
      >
        {signup && (
          <label>
            Name
            <input required name="name" autoComplete="name" />
          </label>
        )}
        <label>
          Email
          <input required type="email" name="email" autoComplete="email" />
        </label>
        <label>
          Password
          <input
            name="password"
            minLength={8}
            required
            type="password"
            autoComplete={signup ? "new-password" : "current-password"}
          />
        </label>
        {signup && <Challenge site={site} resetKey={attempt} />}
        <p role="alert">{error}</p>
        <button>{signup ? "Create account" : "Sign in"}</button>
      </form>
      <Link href={signup ? "/sign-in" : "/sign-up"}>
        {signup ? "Sign in instead" : "Create account"}
      </Link>
    </>
  );
}
