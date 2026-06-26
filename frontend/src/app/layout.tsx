import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Chargeback Defender - AI-Powered Evidence Generation",
  description: "Automatically generate compelling evidence packages to win chargeback disputes",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
