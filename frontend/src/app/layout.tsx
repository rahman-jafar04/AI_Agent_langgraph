import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { Sidebar } from "@/components/Sidebar";

const inter = Inter({ subsets: ["latin"] });

import Providers from "./Providers";

export const metadata: Metadata = {
  title: "AI Social Media Automation",
  description: "Production-ready AI agent for social media automation.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.className} flex min-h-screen bg-black text-white`}>
        <Providers>
          <Sidebar />
          <main className="flex-1 overflow-auto bg-neutral-950">
            {children}
          </main>
        </Providers>
      </body>
    </html>
  );
}
