import { Library } from "@/components/library/Library";
import { catalog, entries } from "@/server/db";
import { requireUser } from "@/server/auth/session";
import { notFound } from "next/navigation";
export default async function Page({ params }: { params: Promise<{ folderId?: string[] }> }) {
  const user = await requireUser();
  const items = await entries(user.id);
  const parent = (await params).folderId?.join("/") ?? null;
  if (parent && !items.some((x) => x.id === parent && !x.run)) notFound();
  return <Library items={items} parent={parent} guest={user.guest} runs={await catalog()} />;
}
