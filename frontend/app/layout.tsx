import type { Metadata } from "next";
import Link from "next/link";
import { ApiStatus } from "@/components/ApiStatus";
import "./globals.css";

export const metadata: Metadata = {
  title: "AD RCM — Recommendation Platform",
  description: "Intelligent Product Recommendation & Ranking Platform",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <nav className="border-b border-slate-800 bg-slate-900/80 backdrop-blur">
          <div className="mx-auto flex max-w-7xl items-center gap-8 px-6 py-4">
            <span className="text-lg font-bold text-brand-500">AD RCM</span>
            <Link href="/" className="text-slate-300 hover:text-white">Dashboard</Link>
            <Link href="/users" className="text-slate-300 hover:text-white">User Intelligence</Link>
            <Link href="/sandbox" className="text-slate-300 hover:text-white">Sandbox</Link>
            <div className="ml-auto">
              <ApiStatus />
            </div>
          </div>
        </nav>
        <main className="mx-auto max-w-7xl px-6 py-8">{children}</main>
      </body>
    </html>
  );
}
