import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = {
  metadataBase: new URL("https://millenial-sans.5x5.studio"),
  title: "Millennial Sans",
  description:
    "An OpenType font for 2005 away-message energy: it lowercases most things, but keeps names capitalized. Built on Geist Sans.",
  openGraph: {
    title: "Millennial Sans",
    description:
      "brb, mom needs the phone line. The font quietly drops the capitals, except on names, places, and brands.",
    url: "https://millenial-sans.5x5.studio",
    siteName: "Millennial Sans",
    type: "website",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
