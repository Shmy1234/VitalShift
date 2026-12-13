import Link from "next/link";
import Image from "next/image";
import { Theme } from "./Controls";
export function Brand() {
  return (
    <Link className="brand" href="/">
      <Image src="/brand/mark.svg" alt="" width={36} height={36} />
      VitalShift
    </Link>
  );
}
export function Header() {
  return (
    <header>
      <Brand />
      <nav>
        <Theme />
        <Link href="/sign-in">Sign in</Link>
      </nav>
    </header>
  );
}
