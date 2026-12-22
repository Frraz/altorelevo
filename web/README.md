# Site Alto Relevo

Next.js estático (`output: "export"`): `pnpm build` gera a pasta `out/`, servida por nginx no Docker.

```bash
pnpm install
pnpm dev      # desenvolvimento
pnpm build    # gera out/
```

- `src/app/` – páginas (início, catálogo, empresas), metadados, sitemap e manifest.
- `public/` – imagens do catálogo, quadros do giro, modelos `.glb`, ícones e imagens OG.
- `scripts/` – conversão dos renders (`catalogo-originais/`, `../models/giro-src/`) para WebP.
- `Dockerfile` + `nginx.conf` – imagem de produção (usada pelo `docker-compose.yml` da raiz).

Detalhes de design em `DESIGN.md`.
