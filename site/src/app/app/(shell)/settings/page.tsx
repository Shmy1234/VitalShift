import { remaining, requireUser } from "@/server/auth/session";
import { rows } from "@/server/db";
import { sql } from "drizzle-orm";
import { Theme } from "@/components/brand/Controls";
export default async function Settings() {
  const u = await requireUser();
  const accounts = await rows<{ providerId: string }>(
    sql`select "providerId" from account where "userId"=${u.id}`,
  );
  const [w] = await rows<{ admin: boolean }>(sql`select admin from workspace where owner=${u.id}`);
  const [stats] = w.admin
    ? await rows<{ last: string; requests: string }>(
        sql`select (select max(at)::text from resets) as last, (select sum(used) from limits where key like 'ai:%') as requests`,
      )
    : [];
  return (
    <>
      <h1>Settings</h1>
      <h2>{u.name}</h2>
      <p>{u.email}</p>
      <p>
        Linked accounts ·{" "}
        {accounts
          .map((x) => (x.providerId === "credential" ? "Email and password" : x.providerId))
          .join(", ")}
      </p>
      <p>
        {await remaining(u)} questions left today {u.guest ? "across all guests" : ""} · Resets at
        midnight UTC
      </p>
      <Theme />
      {stats && (
        <>
          <h2>Administration</h2>
          <p>
            Last reset {stats.last} · Total questions {stats.requests ?? 0}
          </p>
        </>
      )}
    </>
  );
}
