import { sql } from "drizzle-orm";
import { reset, rows } from "@/server/db";
import { guestEmail } from "@/server/auth/config";
export async function GET(req: Request) {
  if (
    !process.env.CRON_SECRET ||
    req.headers.get("authorization") !== "Bearer " + process.env.CRON_SECRET
  )
    return new Response(null, { status: 403 });
  const [guest] = await rows<{ id: string }>(sql`select id from "user" where email=${guestEmail}`);
  await reset(guest.id);
  return Response.json({ ok: true });
}
