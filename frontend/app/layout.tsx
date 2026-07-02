import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Digital Abdulhadi Agent",
  description: "An AI agent representing Abdulhadi's digital presence",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
