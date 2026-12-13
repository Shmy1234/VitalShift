import { notFound } from "next/navigation";
import { providers, captcha } from "@/server/auth/config";
import { Hills } from "@/components/scenery/Hills";
import { Brand } from "@/components/brand/Brand";
import { Demo, Theme } from "@/components/brand/Controls";
import { Access } from "@/components/ui/Access";
export default async function Page({ params }: { params: Promise<{ access: string }> }) {
  const { access } = await params;
  if (!["sign-in", "sign-up"].includes(access)) notFound();
  return (
    <main className="access">
      <div>
        <header>
          <Brand />
          <Theme />
        </header>
        <section>
          <h1>{access === "sign-in" ? "Sign in" : "Create account"}</h1>
          <Demo />
          <Access signup={access === "sign-up"} providers={Object.keys(providers)} site={captcha} />
        </section>
      </div>
      <div className="hero">
        <Hills still />
        <h2>
          Same physiology.
          <br />
          Different observations.
        </h2>
      </div>
    </main>
  );
}
