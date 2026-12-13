import { readFileSync, readdirSync } from "node:fs";
import { sql } from "drizzle-orm";
import { rows } from "../src/server/db";
for (const file of readdirSync("drizzle")
  .filter((x) => x.endsWith(".sql"))
  .sort()) {
  for (const statement of readFileSync("drizzle/" + file, "utf8").split(";"))
    if (statement.trim()) await rows(sql.raw(statement));
}
process.exit(0);
