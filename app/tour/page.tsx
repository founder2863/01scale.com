import type { Metadata } from "next";
import Link from "next/link";
import { IntroVideo } from "../home/intro-player";
import { contact } from "../home/profile";

// The tour page (01SCALE-V1-E0-60): the link Nick sends hiring managers. It plays the same recording as
// Home, through the same player, so re-recording the intro video updates both. In the order a hiring
// manager needs it: who and what (the video), then where to go deeper, then how to get in touch.
const title = "01scale in 60 seconds";
const description =
  "A 60-second tour of Nick's Platform & Apps Portfolio: working prototypes, API-first, with MCP, designed for humans & agents.";

export const metadata: Metadata = {
  metadataBase: new URL("https://www.01scale.com"),
  title,
  description,
  alternates: { canonical: "/tour" },
  openGraph: { type: "website", url: "/tour", siteName: "01scale", title, description },
  twitter: { card: "summary_large_image", title, description },
};

const deeper = [
  { href: "/products", label: "Explore the products" },
  { href: "/platform/architecture", label: "See the platform architecture" },
  { href: "/how-its-built", label: "See how it's built" },
];

export default function Tour() {
  return (
    <section className="hero tour">
      <div className="container">
        <p className="eyebrow">The 60-second tour</p>
        <h1>{title}</h1>
        <p className="lead">A Platform &amp; Apps Portfolio: API-first, with MCP, designed for humans &amp; agents.</p>
        <div className="tour-body">
          <IntroVideo />
          <div className="tour-next">
            <nav className="tour-links" aria-label="Go deeper">
              {deeper.map((link) => (
                <Link key={link.href} href={link.href} className="button">
                  {link.label}
                </Link>
              ))}
            </nav>
            <a className="button tour-contact" href={contact.url} target="_blank" rel="noopener noreferrer">
              {contact.label}
            </a>
          </div>
        </div>
      </div>
    </section>
  );
}
