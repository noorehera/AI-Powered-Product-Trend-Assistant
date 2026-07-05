import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Market Product Trend Assistant",
  description: "AI-powered market intelligence for supplements",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen">
        <header className="border-b bg-white px-6 py-4 shadow-sm">
          <h1 className="text-xl font-semibold text-emerald-800">Market Product Trend Assistant</h1>
          <p className="text-sm text-slate-500">Health & Wellness Supplements Intelligence</p>
        </header>
        <main className="mx-auto max-w-7xl px-6 py-8">{children}</main>
      </body>
    </html>
  );
}
