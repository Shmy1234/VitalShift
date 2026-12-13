"use server";
import { requireUser } from "../auth/session";
import { entries, rows } from "../db";
import { sql } from "drizzle-orm";
import { revalidatePath } from "next/cache";
import { z } from "zod";
const change = z.object({
  id: z.uuid().optional(),
  name: z.string().trim().min(1).max(90).optional(),
  parent: z.uuid().nullable().optional(),
  starred: z.boolean().optional(),
  run: z.string().regex(/^\d+$/).optional(),
});
export async function update(input: z.infer<typeof change>) {
  const user = await requireUser();
  if (user.guest) throw Error("Create an account to edit studies.");
  const { id, parent, name, starred, run } = change.parse(input);
  const owner = user.id;
  const list = await entries(owner);
  if (parent && !list.some((x) => x.id === parent && !x.run)) throw Error("Unknown folder");
  if (!id && name) {
    await rows(
      sql`insert into entries(owner,name,parent,run) values (${owner},${name},${parent ?? null},${run ?? null})`,
    );
  } else if (id) {
    await rows(sql`with recursive descendants as (select id from entries where id=${id} and owner=${owner} union select e.id from entries e join descendants d on e.parent=d.id)
update entries set name=coalesce(${name ?? null},name),starred=coalesce(${starred ?? null},starred),parent=${parent === undefined ? sql`parent` : sql`${parent}::uuid`},touched=now() where id=${id} and owner=${owner} and not exists(select 1 from descendants where id=${parent ?? null})`);
  }
  revalidatePath("/app", "layout");
}
