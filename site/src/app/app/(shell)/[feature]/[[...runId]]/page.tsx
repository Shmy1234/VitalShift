import { notFound } from "next/navigation";
import { features, selection, Query } from "@/server/runs/study";
import { load } from "@/server/runs/load";
import { Research } from "@/components/ui/Study";
import { catalog } from "@/server/db";
import { Picker } from "@/components/library/Picker";
export default async function Page({
  params,
  searchParams,
}: {
  params: Promise<{ feature: string; runId?: string[] }>;
  searchParams: Promise<Query>;
}) {
  const { feature, runId } = await params;
  if (!Object.hasOwn(features, feature) || (runId?.length ?? 0) > 1) notFound();
  const key = feature as keyof typeof features;
  const data = await load(runId?.[0] ?? "800");
  return (
    <>
      <h1>{features[key]}</h1>
      <Picker runs={await catalog()} id={String(data.config.n_patients)} feature={key} />
      <Research data={data} feature={key} s={selection(await searchParams)} />
    </>
  );
}
