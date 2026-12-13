import { notFound } from "next/navigation";
import { rows } from "../db";
import { sql } from "drizzle-orm";
import type { Study } from "./study";
export async function load(id: string) {
  const [row] = await rows<{ data: Study }>(sql`select data from runs where id=${id}`);
  if (!row) notFound();
  return row.data;
}
