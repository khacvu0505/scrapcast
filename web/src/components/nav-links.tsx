"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const LINKS = [
  { href: "/", label: "Tổng quan", icon: "📊" },
  { href: "/sources/", label: "Nguồn dữ liệu", icon: "🛰️" },
];

/** variant "side": vertical list for the desktop sidebar; "bottom": tab bar for phones. */
export function NavLinks({ variant }: { variant: "side" | "bottom" }) {
  const path = usePathname();
  const active = (href: string) => (href === "/" ? path === "/" || path.startsWith("/item") : path.startsWith(href));

  return (
    <>
      {LINKS.map((l) => (
        <Link
          key={l.href}
          href={l.href}
          aria-current={active(l.href) ? "page" : undefined}
          className={
            variant === "side"
              ? `flex min-h-11 items-center gap-2 rounded-lg px-3 text-sm ${active(l.href) ? "bg-bg font-semibold text-accent" : "text-fg2 hover:text-fg"}`
              : `flex min-h-14 flex-1 flex-col items-center justify-center text-xs ${active(l.href) ? "font-semibold text-accent" : "text-fg2"}`
          }
        >
          <span aria-hidden>{l.icon}</span>
          {l.label}
        </Link>
      ))}
    </>
  );
}
