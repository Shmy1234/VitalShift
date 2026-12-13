import localFont from "next/font/local";
import "../theme/tokens.css";
import { Register } from "@/components/brand/Controls";
const display = localFont({
  src: "../../node_modules/@fontsource-variable/fraunces/files/fraunces-latin-wght-normal.woff2",
  variable: "--display",
  weight: "100 900",
});
const body = localFont({
  src: "../../node_modules/@fontsource-variable/inter/files/inter-latin-wght-normal.woff2",
  variable: "--body",
  weight: "100 900",
});
const mono = localFont({
  src: "../../node_modules/@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-400-normal.woff2",
  variable: "--mono",
  preload: false,
});
export const metadata = {
  metadataBase: new URL(process.env.BETTER_AUTH_URL || "http://localhost:3287"),
  manifest: "/manifest.webmanifest",
  title: "VitalShift | Same physiology. Different observations.",
  description: "Study observation policy shift with synthetic patients.",
  icons: { icon: ["/brand/mark.svg", "/brand/16.png", "/brand/32.png"], apple: "/brand/180.png" },
  openGraph: { images: ["/brand/preview.png"] },
};
export default function Root({ children }: { children: React.ReactNode }) {
  return (
    <html
      lang="en"
      suppressHydrationWarning
      className={[body.variable, display.variable, mono.variable].join(" ")}
    >
      <body>
        <script
          dangerouslySetInnerHTML={{
            __html: "try{document.documentElement.dataset.theme=localStorage.theme||''}catch{}",
          }}
        />
        {children}
        <Register />
      </body>
    </html>
  );
}
