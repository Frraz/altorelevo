import fs from "node:fs";
import path from "node:path";
import type { CatalogItem } from "@/content/catalog";
import { FOTO_H, FOTO_W, fotoSrc, fotoSrcSet } from "@/lib/imagens";

/** Roda no build (componente de servidor): só referencia imagens que existem. */
export function hasCatalogImage(slug: string) {
  return fs.existsSync(path.join(process.cwd(), "public", "catalogo", `${slug}.webp`));
}

export function CatalogImage({
  item,
  sizes = "(min-width: 1024px) 25vw, 80vw",
  priority = false,
  className = "",
}: {
  item: CatalogItem;
  sizes?: string;
  priority?: boolean;
  className?: string;
}) {
  if (!hasCatalogImage(item.slug)) {
    return (
      <div
        className={`flex aspect-[4/5] items-end bg-wine-800 p-5 ${className}`}
        role="img"
        aria-label={`${item.name} (imagem em breve)`}
      >
        <span className="max-w-[12ch] text-2xl font-extrabold leading-tight tracking-tight text-gold-400/80">{item.name}</span>
      </div>
    );
  }
  return (
    // eslint-disable-next-line @next/next/no-img-element
    <img
      src={fotoSrc(item.slug)}
      srcSet={fotoSrcSet(item.slug)}
      sizes={sizes}
      alt={item.name}
      width={FOTO_W}
      height={FOTO_H}
      loading={priority ? "eager" : "lazy"}
      decoding="async"
      className={`aspect-[4/5] w-full object-cover ${className}`}
    />
  );
}

/** Render de uma peça pelo slug (inclui peças fora do catálogo, como a placa do logo). */
export function PieceImage({
  slug,
  alt,
  sizes,
  className = "",
}: {
  slug: string;
  alt: string;
  sizes: string;
  className?: string;
}) {
  if (!hasCatalogImage(slug)) return <div className={`bg-wine-800 ${className}`} role={alt ? "img" : undefined} aria-label={alt || undefined} />;
  return (
    // eslint-disable-next-line @next/next/no-img-element
    <img
      src={fotoSrc(slug)}
      srcSet={fotoSrcSet(slug)}
      sizes={sizes}
      alt={alt}
      width={FOTO_W}
      height={FOTO_H}
      loading="lazy"
      decoding="async"
      className={className}
    />
  );
}
