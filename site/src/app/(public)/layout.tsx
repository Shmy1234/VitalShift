import Link from "next/link";
import { Header } from "@/components/brand/Brand";
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <>
      <Header />
      <main>{children}</main>
      <footer>
        <span>VitalShift · Synthetic research only</span>
        <nav>
          <Link href="/ai">AI</Link>
          <Link href="/download">Download</Link>
          <Link href="/privacy">Privacy</Link>
          <Link href="/terms">Terms</Link>
        </nav>
      </footer>
    </>
  );
}
