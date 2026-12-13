import { readFileSync, readdirSync } from "node:fs";
import { sql } from "drizzle-orm";
import { rows, initialize, reset } from "../src/server/db";
import { guest } from "../src/server/auth/config";
for (const name of readdirSync("data/runs").filter((x) => x.endsWith(".json"))) {
  const data = readFileSync("data/runs/" + name, "utf8");
  await rows(
    sql`insert into runs values (${name.split(".")[0]},${data}::jsonb) on conflict(id) do update set data=excluded.data`,
  );
}
const id = (await guest()).user.id;
await initialize(id);
await reset(id);
process.exit(0);
