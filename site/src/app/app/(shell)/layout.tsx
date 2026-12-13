import { requireUser, remaining } from "@/server/auth/session";
import { captcha } from "@/server/auth/config";
import { catalog } from "@/server/db";
import { Shell } from "@/components/shell/Shell";
export default async function Layout({ children }: { children: React.ReactNode }) {
  const u = await requireUser();
  return (
    <Shell
      runs={await catalog()}
      guest={u.guest}
      left={await remaining(u)}
      site={u.guest ? captcha : ""}
    >
      {children}
    </Shell>
  );
}
