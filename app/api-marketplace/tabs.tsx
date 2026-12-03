import Link from "next/link";

// The API Marketplace's two levels (01SCALE-V1-E0-58): the generic overview, then each marketplace.
export const MARKETPLACE_PAGES = [
  { href: "/api-marketplace", label: "What an API marketplace is" },
  { href: "/api-marketplace/platform", label: "01scale Platform APIs" },
  { href: "/api-marketplace/travel", label: "Travel API Marketplace (example)" },
] as const;

export default function MarketplaceTabs({ current }: { current: string }) {
  return (
    <nav className="page-tabs" aria-label="API Marketplace sections">
      {MARKETPLACE_PAGES.map((page) => (
        <Link key={page.href} href={page.href} aria-current={page.href === current ? "page" : undefined}>
          {page.label}
        </Link>
      ))}
    </nav>
  );
}
