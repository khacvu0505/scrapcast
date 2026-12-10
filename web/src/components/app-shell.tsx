import Link from "next/link";
import type { ReactNode } from "react";
import { NavLinks } from "./nav-links";
import { ThemeToggle } from "./theme-toggle";

/** Sidebar on desktop (>= 1024 px), top bar + bottom tab bar on phones. */
export function AppShell({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-dvh lg:flex">
      <aside className="hidden w-60 shrink-0 flex-col gap-1 border-r border-line bg-card p-4 lg:sticky lg:top-0 lg:flex lg:h-dvh">
        <Link href="/" className="mb-4 px-3 text-lg font-bold">
          ScrapCast
        </Link>
        <NavLinks variant="side" />
        <div className="mt-auto">
          <ThemeToggle className="w-full" />
        </div>
      </aside>

      <header className="sticky top-0 z-10 flex items-center justify-between border-b border-line bg-card px-4 py-2 lg:hidden">
        <Link href="/" className="text-lg font-bold">
          ScrapCast
        </Link>
        <ThemeToggle />
      </header>

      <main className="mx-auto w-full max-w-6xl flex-1 px-4 pt-4 pb-24 lg:px-8 lg:pb-10">{children}</main>

      <nav className="fixed inset-x-0 bottom-0 z-10 flex border-t border-line bg-card pb-[env(safe-area-inset-bottom)] lg:hidden">
        <NavLinks variant="bottom" />
      </nav>
    </div>
  );
}
