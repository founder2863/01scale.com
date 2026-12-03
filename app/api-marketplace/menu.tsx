"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";

// The header's "API Marketplace" menu (01SCALE-V1-E0-58): the generic overview, then the two marketplaces.
export default function MarketplaceMenu() {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    function onPointerDown(event: PointerEvent) {
      if (!ref.current?.contains(event.target as Node)) setOpen(false);
    }
    function onKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") setOpen(false);
    }
    document.addEventListener("pointerdown", onPointerDown);
    document.addEventListener("keydown", onKeyDown);
    return () => {
      document.removeEventListener("pointerdown", onPointerDown);
      document.removeEventListener("keydown", onKeyDown);
    };
  }, [open]);

  const close = () => setOpen(false);

  return (
    <div className="menu" ref={ref}>
      <button
        type="button"
        className="menu-button"
        aria-expanded={open}
        aria-controls="marketplace-menu"
        onClick={() => setOpen(!open)}
      >
        <span className="nav-long">API Marketplace</span>
        <span className="nav-short">APIs</span> <span aria-hidden="true">▾</span>
      </button>
      {open && (
        <div className="menu-panel" id="marketplace-menu">
          <div className="menu-groups">
            <div className="menu-group">
              <div className="menu-group-title">
                <Link className="menu-group-link" href="/api-marketplace" onClick={close}>
                  <span>API Marketplace</span>
                </Link>
                <span className="menu-group-heading">What goes into one, and how I would build it</span>
              </div>
              <ul className="menu-items is-open">
                <li>
                  <Link href="/api-marketplace/platform" onClick={close}>
                    <span>01scale Platform APIs</span>
                  </Link>
                </li>
                <li>
                  <Link href="/api-marketplace/travel" onClick={close}>
                    <span>Travel API Marketplace (example)</span>
                  </Link>
                </li>
              </ul>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
