import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI University - Student Management Platform",
  description: "A comprehensive student learning and management platform with AI-powered advisors",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="antialiased">
        {children}
      </body>
    </html>
  );
}
