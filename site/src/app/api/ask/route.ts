import { allow, challenge, current, quota, sameOrigin } from "@/server/auth/session";
import { consume } from "@/server/db";
import { answer } from "@/server/ai/answer";
import { selection } from "@/server/runs/study";
import { load } from "@/server/runs/load";
import { z } from "zod";
export async function POST(req: Request) {
  const u = await current();
  if (!u || !sameOrigin(req)) return new Response("Sign in again to ask.", { status: 403 });
  if (!(await allow(req, "questions", 30)))
    return new Response("Wait a minute and retry.", { status: 429 });
  const input = z
    .object({
      run: z.string().regex(/^\d+$/),
      question: z.string().trim().min(1).max(700),
      params: z.record(z.string(), z.string()),
      token: z.string().optional(),
    })
    .safeParse(await req.json().catch(() => null));
  if (!input.success) return new Response("Choose a cell and enter a question.", { status: 400 });
  const { run, question, params, token } = input.data;
  if (u.guest && !(await challenge(token)))
    return new Response("Complete verification and retry.", { status: 403 });
  const study = await load(run);
  const { key, limit } = quota(u);
  if (!(await consume(key, limit)))
    return new Response(
      "Daily limit reached. Open the interval below or try again tomorrow (UTC).",
      { status: 429 },
    );
  try {
    return await answer(study, selection(params), question);
  } catch {
    return new Response("Live answers are unavailable. Open the saved interval or retry later.", {
      status: 503,
    });
  }
}
