import type { Metadata } from "next";
import Link from "next/link";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});
const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "thirdParty build-wizard",
  description:
    "Browse build docs, edit CMake option intent (YAML), and maintain thirdparty-config.ps1",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className={`${geistSans.variable} ${geistMono.variable}`}>
        <header className="bw-topbar">
          <div className="bw-topbarInner">
            <Link href="/" className="bw-brand">
              build-wizard
              <span>thirdParty</span>
            </Link>
            <nav className="bw-topnav" aria-label="Main">
              <Link href="/" className="bw-navLink">
                Packages
              </Link>
              <Link href="/thirdparty-config" className="bw-navLink">
                thirdparty-config.ps1
              </Link>
            </nav>
          </div>
        </header>
        <div className="bw-page">{children}</div>
      </body>
    </html>
  );
}
