
import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "RA Intelligence | Revenue Assurance",
  description: "Enterprise Revenue Assurance Intelligence Platform",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="fr">
      <body>{children}</body>
    </html>
  );
}
