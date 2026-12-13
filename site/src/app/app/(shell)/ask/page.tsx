import { Ask } from "@/components/ai/Ask";
import { catalog } from "@/server/db";
import { captcha } from "@/server/auth/config";
import { requireUser } from "@/server/auth/session";
export default async function Page() {
  return (
    <>
      <h1>Ask AI</h1>
      <Ask runs={await catalog()} site={(await requireUser()).guest ? captcha : ""} />
    </>
  );
}
