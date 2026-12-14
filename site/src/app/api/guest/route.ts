import { auth, credentials } from "@/server/auth/config";
import { allow, current, sameOrigin } from "@/server/auth/session";
export async function POST(req: Request) {
  if (!sameOrigin(req) || !(await allow(req, "guest", 60)))
    return new Response("Wait a minute and try the demo again.", { status: 429 });
  const next = new URL(req.url).searchParams.get("next") || "/app";
  const destination = /^\/app(\/[a-z-]+\/\d+(\?[a-z0-9=&]+)?)?$/.test(next) ? next : "/app";
  const headers = new Headers({ location: destination });
  if (!(await current())?.guest) {
    const body = credentials();
    let response = await auth().api.signInEmail({ body, asResponse: true });
    if (!response.ok)
      response = await auth().api.signUpEmail({
        body: { ...body, name: "Guest" },
        asResponse: true,
      });
    for (const cookie of response.headers.getSetCookie()) headers.append("set-cookie", cookie);
  }
  return new Response(null, { status: 303, headers });
}
