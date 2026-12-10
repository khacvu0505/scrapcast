import type { Metadata } from "next";
import { Be_Vietnam_Pro } from "next/font/google";
import { AppShell } from "@/components/app-shell";
import { THEME_INIT_SCRIPT } from "@/components/theme-toggle";
import "./globals.css";

// Vietnamese subset so diacritics (đ, ơ, ư, …) render in the same font.
const beVietnam = Be_Vietnam_Pro({
  variable: "--font-be-vietnam",
  subsets: ["latin", "vietnamese"],
  weight: ["400", "500", "600", "700"],
});

export const metadata: Metadata = {
  title: "ScrapCast — Giá phế liệu",
  description: "Theo dõi giá phế liệu ở vựa so với giá kim loại thế giới. Không phải lời khuyên mua bán.",
  robots: { index: false, follow: false },
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    // the theme class is added by THEME_INIT_SCRIPT before React hydrates
    <html lang="vi" className={`${beVietnam.variable} antialiased`} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: THEME_INIT_SCRIPT }} />
      </head>
      <body className="font-sans">
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}
