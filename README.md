# Portfólio Pedro Salce

Cópia estática do portfólio que estava no Framer (pedrosalce.framer.website), sem nenhuma dependência do Framer.

## Pastas

| Pasta | O que é |
|---|---|
| `site/` | **O site publicado.** Cada página é uma pasta com `index.html` (ex.: `site/projects/cabeceo/index.html` → `/projects/cabeceo/`). |
| `site/assets/img` | Imagens em versão web (máx. 2400 px). |
| `site/assets/video` | Vídeos que estavam hospedados no Framer. |
| `site/assets/fonts` | Fontes usadas pelo site. |
| `site/assets/js/site.js` | Script que substitui o que o Framer fazia: barra que some/volta ao rolar, cursor, troca de idioma, busca de projetos, rolagem suave, parallax e animações de entrada. |
| `site/assets/css/fx.css` | Animações e hovers: curva de mola do Framer, menu com `//` piscando, botões, card de projeto com nome no hover. |
| `site/assets/js/vendor/` | Lenis (rolagem suave, licença MIT). |
| `originais/` | Imagens na resolução original baixada do Framer (algumas com 9600 px). Não vão para o ar. |
| `animacoes/` | Parâmetros originais das animações de entrada de cada página (para recriar depois). |
| `fonte-framer/` | HTML original do Framer, guardado como referência. |
| `ferramentas/` | Scripts usados para gerar a cópia e compará-la com o original. |

## Páginas

Português e inglês (`/en/...`): home, projetos, contato, 6 trabalhos (vidya, cabeceo, somos, só-meu, cambará, japao), políticas legais, 404 e `obrigado` (confirmação do formulário).

## Publicação

Cloudflare (Worker "work", configurado em `wrangler.jsonc`), conectado a este repositório: cada envio para `main` publica o site. Configuração: sem comando de build, pasta de saída `site`. Limite da Cloudflare: 25 MiB por arquivo (o vídeo do Cabeceo foi recomprimido; o original está em `originais/video/`).

O formulário de contato abre o e-mail do visitante já preenchido. O endereço de destino fica em `site/contato.txt` (uma linha só, com o e-mail).

## Vídeo do Vimeo

Japão / Korea usa o vídeo Vimeo `1215657582`.

## Efeitos

- **Animações de entrada**: elementos com `data-fx="up"` (sobe 30 px), `"zoom"` (imagem do topo 110% → 100%) ou `"reveal"` (sobe ao entrar na tela). Atraso por `--fx-delay`.
- **Parallax**: `data-speed` = fator do deslocamento (0.3 nos topos, -0.1 nos blocos da home), medido no original.
- **Card de projeto**: o nome no hover fica numa camada `.pcard-ov` do tamanho da área visível da imagem; posição e tamanho escalam com o card. Os nomes ficam em `TITLES` no `ferramentas/build.py`.
