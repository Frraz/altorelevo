/** Fotos do catálogo: <slug>.webp (1280 px), <slug>-800.webp e <slug>-400.webp, todas 4:5. */
export function fotoSrc(slug: string) {
  return `/catalogo/${slug}.webp`;
}

export function fotoSrcSet(slug: string) {
  return `/catalogo/${slug}-400.webp 400w, /catalogo/${slug}-800.webp 800w, /catalogo/${slug}.webp 1280w`;
}

export const FOTO_W = 1280;
export const FOTO_H = 1600;
