import type { Metadata } from "next";
import { Inter, Outfit } from "next/font/google";
import "./globals.css";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
});

const outfit = Outfit({
  subsets: ["latin"],
  variable: "--font-outfit",
  display: "swap",
});

export const metadata: Metadata = {
  title: "AURA AI — Facial Beauty & Symmetry Report",
  description: "Upload a selfie to receive an instant, detailed visual report on your facial symmetry, facial proportions, and structural insights.",
  keywords: ["facial analysis", "facial symmetry", "beauty report", "aura ai", "golden ratio", "face shape"],
  authors: [{ name: "AURA AI Team" }],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      className={`${inter.variable} ${outfit.variable} h-full antialiased dark`}
    >
      <body className="min-h-full flex flex-col bg-[#080808] text-white font-sans">
        {children}
      </body>
    </html>
  );
}
