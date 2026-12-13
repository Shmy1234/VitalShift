import { headers } from "next/headers";
import { redirect } from "next/navigation";
import { auth, guestEmail, captcha } from "./config";
import { consume, initialize, rows } from "../db";
import { createHash } from "node:crypto";
import { sql } from "drizzle-orm";
export async function current() {
  const session = await auth().api.getSession({ headers: await headers() });
  if (!session) return null;
  return { ...session.user, guest: session.user.email === guestEmail };
}
export async function requireUser() {
  const user = await current();
  if (!user) redirect("/sign-in");
  await initialize(user.id);
  return user;
}
export function sameOrigin(req: Request) {
  const origin = req.headers.get("origin");
  return (
    origin ===
    (process.env.BETTER_AUTH_URL
      ? new URL(process.env.BETTER_AUTH_URL).origin
      : new URL(req.url).origin)
  );
}
export function clientIp(req: Request) {
  const custom = process.env.TRUST_PROXY_IP_HEADER?.trim().toLowerCase();
  const raw =
    req.headers.get("x-vercel-forwarded-for") ||
    (custom ? req.headers.get(custom) : null) ||
    req.headers.get("cf-connecting-ip") ||
    req.headers.get("x-real-ip") ||
    req.headers.get("x-forwarded-for");
  return raw?.split(",")[0]?.trim() || "local";
}
export async function allow(req: Request, key: string, max: number) {
  const ip = clientIp(req);
  return consume(
    key +
      ":" +
      createHash("sha256").update(ip).digest("hex") +
      ":" +
      Math.floor(Date.now() / 60000),
    max,
  );
}
export async function challenge(token: unknown) {
  if (!captcha) return true;
  if (typeof token !== "string" || !token) return false;
  const result = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
    method: "POST",
    body: new URLSearchParams({ secret: process.env.TURNSTILE_SECRET_KEY ?? "", response: token }),
  });
  return (await result.json()).success === true;
}
export function quota(user: { guest: boolean; id: string }) {
  const limit = user.guest ? Number(process.env.GUEST_DAILY_AI_LIMIT || 50) : 20;
  return { limit, key: "ai:" + new Date().toISOString().slice(0, 10) + ":" + user.id };
}
export async function remaining(user: { guest: boolean; id: string }) {
  const { limit, key } = quota(user);
  const [r] = await rows<{ used: number }>(sql`select used from limits where key=${key}`);
  return Math.max(0, limit - (r?.used ?? 0));
}
