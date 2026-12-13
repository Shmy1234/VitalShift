import postgres from "postgres";
import { drizzle as local } from "drizzle-orm/postgres-js";
import { drizzle as cloud } from "drizzle-orm/neon-http";
import { neon } from "@neondatabase/serverless";
import { sql, SQL } from "drizzle-orm";
const url = process.env.DATABASE_URL;
export function connect() {
  if (!url) throw Error("Configure DATABASE_URL");
  return /^(localhost|127\.0\.0\.1)$/.test(new URL(url).hostname)
    ? local(postgres(url, { max: 3, idle_timeout: 5, prepare: false }))
    : cloud(neon(url));
}
let db: ReturnType<typeof connect> | undefined;
export function database() {
  return (db ??= connect());
}
export async function rows<T>(statement: SQL): Promise<T[]> {
  const result = await database().execute(statement);
  return (Array.isArray(result) ? result : result.rows) as T[];
}
export const catalog = () => rows<{ id: string }>(sql`select id from runs order by id::int`);
export type Entry = {
  id: string;
  parent: string | null;
  name: string;
  run: string | null;
  starred: boolean;
  touched: string;
};
export const entries = (owner: string) =>
  rows<Entry>(
    sql`select *,touched::text from entries where owner=${owner} order by entries.touched desc,entries.name`,
  );
export async function initialize(owner: string) {
  await rows(sql`with added as (insert into workspace(owner) values (${owner}) on conflict do nothing returning owner),
folder as (insert into entries(owner,name) select owner,'Getting started' from added returning id,owner)
insert into entries(owner,parent,name,run) select folder.owner,folder.id,'Synthetic study · '||runs.id||' patients',runs.id from folder cross join runs`);
}
export async function reset(owner: string) {
  await rows(sql`with cleared as (delete from entries where owner=${owner}), folder as (insert into entries(owner,name) values (${owner},'Getting started') returning id)
insert into entries(owner,parent,name,run) select ${owner},folder.id,'Synthetic study · '||runs.id||' patients',runs.id from folder cross join runs`);
  await rows(sql`insert into resets default values`);
}
export async function consume(key: string, max: number) {
  return (
    (
      await rows(
        sql`insert into limits(key,used) values (${key},1) on conflict(key) do update set used=limits.used+1 where limits.used<${max} returning used`,
      )
    ).length > 0
  );
}
