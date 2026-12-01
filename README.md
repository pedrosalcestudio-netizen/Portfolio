# Portfólio Pedro Salce

Cópia estática do portfólio que estava no Framer (pedrosalce.framer.website), sem nenhuma dependência do Framer.

## Pastas

| Pasta | O que é |
|---|---|
| `site/` | **O site publicado.** Cada página é uma pasta com `index.html` (ex.: `site/projects/cabeceo/index.html` → `/projects/cabeceo/`). |
| `site/assets/img` | Imagens em versão web (máx. 2400 px). |
| `site/assets/video` | Vídeos que estavam hospedados no Framer. |
| `site/assets/fonts` | Fontes usadas pelo site. |
| `site/assets/js/site.js` | Pequeno script que substitui o que o Framer fazia: barra que some/volta ao rolar, cursor, troca de idioma, busca de projetos. |
| `originais/` | Imagens na resolução original baixada do Framer (algumas com 9600 px). Não vão para o ar. |
| `animacoes/` | Parâmetros originais das animações de entrada de cada página (para recriar depois). |
| `fonte-framer/` | HTML original do Framer, guardado como referência. |
| `ferramentas/` | Scripts usados para gerar a cópia e compará-la com o original. |

## Páginas

Português e inglês (`/en/...`): home, projetos, contato, 6 trabalhos (vidya, cabeceo, somos, só-meu, cambará, japao), políticas legais, 404 e `obrigado` (confirmação do formulário).

## Publicação

Configurado para Netlify (`netlify.toml` publica a pasta `site/`). O formulário de contato usa Netlify Forms; as mensagens aparecem no painel da Netlify em *Forms*.

## Vídeo do Vimeo

Japão / Korea usa o vídeo Vimeo `1215657582`.
