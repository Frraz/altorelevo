"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { nav, quoteMessage, whatsappLink } from "@/content/site";

export function SiteHeader() {
  const [scrolled, setScrolled] = useState(false);
  const [open, setOpen] = useState(false);
  const pathname = usePathname();

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 24);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  // fecha o menu ao trocar de página (ajuste durante a renderização, sem efeito)
  const [lastPath, setLastPath] = useState(pathname);
  if (pathname !== lastPath) {
    setLastPath(pathname);
    setOpen(false);
  }

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open]);

  return (
    <header
      className={`fixed inset-x-0 top-0 z-50 transition-[background-color,box-shadow] duration-300 ${
        scrolled || open ? "bg-wine-950/92 shadow-[0_1px_0_rgb(245_238_220/0.08)] backdrop-blur-md" : ""
      }`}
    >
      <div className="wrap flex h-[4.5rem] items-center justify-between gap-6">
        <Link href="/" className="-m-2 flex shrink-0 items-center p-2" aria-label="Alto Relevo, página inicial">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src="/brand/alto-relevo-horizontal-cor-sobre-vinho.svg"
            alt=""
            width={190}
            height={46}
            className="h-10 w-auto sm:h-11"
          />
        </Link>

        <nav aria-label="Principal" className="hidden items-center gap-8 lg:flex">
          {nav.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className="text-[0.95rem] font-semibold text-cream-300 transition-colors hover:text-cream-100"
              aria-current={pathname === item.href ? "page" : undefined}
            >
              {item.label}
            </Link>
          ))}
          <a href={whatsappLink(quoteMessage())} target="_blank" rel="noopener" className="btn btn-gold !min-h-11 !py-2.5">
            Pedir orçamento
          </a>
        </nav>

        <button
          type="button"
          className="-mr-2 flex h-11 w-11 items-center justify-center rounded-md lg:hidden"
          aria-expanded={open}
          aria-controls="menu-mobile"
          onClick={() => setOpen((v) => !v)}
        >
          <span className="sr-only">{open ? "Fechar menu" : "Abrir menu"}</span>
          <span aria-hidden className="relative block h-3.5 w-6">
            <span
              className={`absolute left-0 h-0.5 w-6 rounded bg-cream-100 transition-transform duration-300 ${open ? "top-1.5 rotate-45" : "top-0"}`}
            />
            <span
              className={`absolute left-0 h-0.5 w-6 rounded bg-cream-100 transition-transform duration-300 ${open ? "top-1.5 -rotate-45" : "top-3"}`}
            />
          </span>
        </button>
      </div>

      <nav
        id="menu-mobile"
        aria-label="Principal"
        hidden={!open}
        className="wrap border-t border-wine-700/60 pb-8 pt-4 lg:hidden"
      >
        <ul className="flex flex-col">
          {nav.map((item) => (
            <li key={item.href}>
              <Link href={item.href} className="block py-3 text-xl font-bold" onClick={() => setOpen(false)}>
                {item.label}
              </Link>
            </li>
          ))}
        </ul>
        <a href={whatsappLink(quoteMessage())} target="_blank" rel="noopener" className="btn btn-gold mt-5 w-full justify-center">
          Pedir orçamento
        </a>
      </nav>
    </header>
  );
}
