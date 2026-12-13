import { auth, guestEmail } from "@/server/auth/config";
import { allow, challenge, sameOrigin } from "@/server/auth/session";
async function handle(req: Request) {
  const path = new URL(req.url).pathname.slice("/api/auth/".length);
  if (req.method === "GET" && /^(callback\/(github|google)|get-session)$/.test(path))
    return auth().handler(req);
  if (
    req.method !== "POST" ||
    !sameOrigin(req) ||
    !["sign-in/email", "sign-up/email", "sign-in/social", "sign-out"].includes(path)
  )
    return new Response(null, { status: 403 });
  if (path !== "sign-out" && !(await allow(req, path, 30)))
    return Response.json({ message: "Please wait a minute and retry." }, { status: 429 });
  if (path.endsWith("/email")) {
    const body = await req
      .clone()
      .json()
      .catch(() => null);
    if (
      !body ||
      typeof body.email !== "string" ||
      body.email.trim().toLowerCase() === guestEmail ||
      (path === "sign-up/email" && !(await challenge(req.headers.get("x-challenge"))))
    )
      return Response.json(
        { message: "Check your email and verification, then retry." },
        { status: 400 },
      );
  }
  return auth().handler(req);
}
export { handle as GET, handle as POST };
