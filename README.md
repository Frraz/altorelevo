# Alto Relevo

Site e identidade visual da Alto Relevo (impressão 3D). O site é 100% estático (Next.js com `output: "export"`) e roda em Docker com nginx.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `web/` | Site Next.js. `public/` tem as imagens do catálogo, quadros do giro, modelos `.glb` e ícones usados em produção. |
| `brand/` | Identidade visual: scripts de vetorização (`src/`), SVGs, exports PNG, favicons e imagens de referência (`referencias/`). |
| `models/` | Cenas e peças do Blender geradas por script (`src/`), lotes de render e otimização dos GLBs. |
| `deploy/` | Script de atualização no VPS e exemplo de proxy reverso. |
| `docs/` | Guias de referência. |

## Rodar localmente

```bash
./start.sh          # build final servido em http://localhost:3000 (como em produção)
./start.sh --dev    # modo de edição com recarga automática
```

Requer Node 22+ e pnpm.

## Deploy no VPS (Docker)

```bash
git clone https://github.com/Frraz/altorelevo.git
cd altorelevo
docker compose up -d --build        # site em 127.0.0.1:8080 (mude com PORTA=xxxx)
```

Depois aponte o domínio para o container com um proxy reverso com HTTPS. Exemplo com o nginx do VPS em `deploy/nginx-host.conf`:

```bash
sudo cp deploy/nginx-host.conf /etc/nginx/sites-available/altorelevo
sudo ln -s /etc/nginx/sites-available/altorelevo /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
sudo certbot --nginx -d altorelevo.ferzion.com.br
```

Para publicar uma nova versão:

```bash
./deploy/atualizar.sh
```

## O que não está no repositório

Renders brutos e intermediários ficam só na máquina de produção de conteúdo (ver `.gitignore`):

- `web/catalogo-originais/` – PNGs originais do catálogo (`models/lote.sh foto …`), convertidos para WebP por `web/scripts/imagens-catalogo.sh`.
- `models/giro-src/` – quadros do giro (`models/lote.sh giro …`), convertidos por `web/scripts/giro.sh`.
- `models/previas/`, `models/logs/` – prévias e logs de render.
- `models/assets/{hdri,tex,modelos}` – assets CC0 do Poly Haven, baixados com `python3 models/assets/baixar.py`.
- `brand/.venv/` – ambiente Python dos scripts de marca.
