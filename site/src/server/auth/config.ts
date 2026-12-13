import { betterAuth } from "better-auth";
import { drizzleAdapter } from "better-auth/adapters/drizzle";
import { createHmac } from "node:crypto";
import { database } from "../db";
import * as schema from "../db/schema";
const env = process.env;
export const guestEmail = "guest@vitalshift.invalid";
export function credentials() {
  return {
    email: guestEmail,
    password: createHmac("sha256", env.BETTER_AUTH_SECRET ?? "")
      .update(guestEmail)
      .digest("hex"),
  };
}
export const providers = {
  ...(env.GITHUB_CLIENT_ID && env.GITHUB_CLIENT_SECRET
    ? { github: { clientId: env.GITHUB_CLIENT_ID, clientSecret: env.GITHUB_CLIENT_SECRET } }
    : {}),
  ...(env.GOOGLE_CLIENT_ID && env.GOOGLE_CLIENT_SECRET
    ? { google: { clientId: env.GOOGLE_CLIENT_ID, clientSecret: env.GOOGLE_CLIENT_SECRET } }
    : {}),
};
export const captcha = (env.TURNSTILE_SECRET_KEY && env.TURNSTILE_SITE_KEY) || "";
function create() {
  return betterAuth({
    database: drizzleAdapter(database(), { provider: "pg", schema }),
    emailAndPassword: { enabled: true },
    socialProviders: providers,
    account: { accountLinking: { enabled: false } },
  });
}
let instance: ReturnType<typeof create> | undefined;
export function auth() {
  return (instance ??= create());
}
export async function guest() {
  const body = credentials();
  try {
    return await auth().api.signInEmail({ body });
  } catch {
    return auth().api.signUpEmail({ body: { ...body, name: "Guest" } });
  }
}
