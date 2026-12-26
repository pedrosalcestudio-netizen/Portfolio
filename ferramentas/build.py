"""Monta a cópia estática a partir das páginas renderizadas do Framer.

Entrada: raw/rendered/*.html  (DOM final de cada página, já com tudo carregado)
Saída:   site/  (uma pasta por URL, com index.html, e assets locais)
"""
import glob
import json
import os
import re
import urllib.parse

from bs4 import BeautifulSoup, Comment

BASE = 'https://pedrosalce.framer.website/'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDERED = os.path.join(ROOT, 'fonte-framer/html')  # HTML do servidor: tem os layouts desktop, tablet e mobile
OUT = os.path.join(ROOT, 'site')
VIMEO_ID = '1215657582'
CONTACT_FILE = '/contato.txt'  # o endereço de destino fica só neste arquivo (editado pelo dono do site)
_REND = os.path.join(ROOT, 'fonte-framer/renderizado')
CURSOR_PAGES = {os.path.basename(f)[:-5]: 'framer-1hohkz2' in open(f, encoding='utf-8').read()
                for f in glob.glob(os.path.join(_REND, '*.html'))}


# Velocidades de parallax medidas no original (translateY = scrollY * fator)
PARALLAX = {
    'framer-1iylh33': 0.3, 'framer-67v1nd': 0.3, 'framer-vshutp': 0.3, 'framer-1erva3x': 0.3,  # topos (Hero)
    'framer-jx2mu3': -0.1, 'framer-k3u5db': -0.1, 'framer-1id38xf': -0.1,  # blocos da home
}

# Nome mostrado no hover de cada card de projeto
TITLES = {
    'pt': {'vidya': 'Vidya Studio', 'cabeceo': 'Cabeceo', 'somos': 'Somos - Boutique Flats',
           'só-meu': 'Só Meu', 'cambará': 'Cambará', 'japao': 'Japão / Korea'},
    'en': {'vidya': 'Vidya Studio', 'cabeceo': 'Cabeceo', 'somos': 'Somos - Boutique Flats',
           'só-meu': 'Só Meu', 'cambará': 'Cambará', 'japao': 'Japan / Korea'},
}


UI = {
    'pt': {'home': 'home', 'projects': 'projetos', 'contact': 'contato', 'nav': 'Principal',
           'h_nav': 'navegação', 'h_social': 'redes', 'h_contact': 'contato', 'mail': 'e-mail',
           'cta': 'vamos <span class="nw"><em>conversar?</em></span>', 'top': 'voltar ao topo', 'rights': 'Pedro Salce',
           'next': 'próximo projeto', 'all': 'todos os projetos', 'home_label': 'Pedro Salce — início',
           'tag': 'Tudo<em>Pode</em>SerQualquerCoisa'},
    'en': {'home': 'home', 'projects': 'projects', 'contact': 'contact', 'nav': 'Main',
           'h_nav': 'navigation', 'h_social': 'social', 'h_contact': 'contact', 'mail': 'e-mail',
           'cta': "let's <span class=\"nw\"><em>talk?</em></span>", 'top': 'back to top', 'rights': 'Pedro Salce',
           'next': 'next project', 'all': 'all projects', 'home_label': 'Pedro Salce — home',
           'tag': 'Anything<em>Can</em>BeEverything'},
}
PROJECT_ORDER = ['vidya', 'cabeceo', 'somos', 'só-meu', 'cambará', 'japao']
LINKEDIN = 'https://www.linkedin.com/in/pedro-salce/'
BEHANCE = 'https://www.behance.net/pedrosalce'
PHONE_LABEL = '(11) 98613 1860'
PHONE_WA = 'https://wa.me/5511986131860'
POSTER_IMG = '/assets/img/1762IH87K6f5WYC3ulQX40AfhY.png'


def page_path(name):
    """Caminho público da página no idioma pt (sem /en)."""
    base = name[4:] if name.startswith('en__') else ('' if name in ('en', 'index') else name)
    return '/' + '/'.join(base.split('__')) + '/' if base else '/'


def header_html(name, lang):
    t = UI[lang]
    pre = '/en' if lang == 'en' else ''
    path = page_path(name)
    cur = path.split('/')[1] if path != '/' else ''
    def link(href, label, key):
        aria = ' aria-current="page"' if key == cur or (key == 'projects' and cur == 'projects') else ''
        return f'<a class="navlink" href="{pre}{href}"{aria}><span class="nav-slash">/</span><span data-mutate-hover>{label}</span></a>'
    q = urllib.parse.quote
    pt_href, en_href = q(path), q('/en' + path)
    return (f'<header class="sn" data-scroll-nav data-tone>'
            f'<a class="sn-logo" href="{pre}/" aria-label="{t["home_label"]}">'
            f'<img src="/assets/img/logo-pedrosalce-branco.png" alt="Pedro Salce" width="1780" height="808"></a>'
            f'<nav class="sn-links navgroup" aria-label="{t["nav"]}">'
            f'{link("/", t["home"], "")}{link("/#projects", t["projects"], "projects")}{link("/contact/", t["contact"], "contact")}'
            f'</nav>'
            f'<div class="sn-lang" aria-label="Idioma / Language">'
            f'<a href="{pt_href}" hreflang="pt-BR"{" aria-current=\"true\"" if lang == "pt" else ""}>PT</a>'
            f'<span aria-hidden="true">/</span>'
            f'<a href="{en_href}" hreflang="en"{" aria-current=\"true\"" if lang == "en" else ""}>EN</a>'
            f'</div></header>')


def footer_html(name, lang):
    t = UI[lang]
    pre = '/en' if lang == 'en' else ''
    path = page_path(name)
    is_project = path.startswith('/projects/') and path != '/projects/'
    is_contact = path == '/contact/'
    cols = (f'<div class="sf-col"><p class="sf-h">{t["h_nav"]}</p>'
            f'<a href="{pre}/">/ {t["home"]}</a><a href="{pre}/#projects">/ {t["projects"]}</a><a href="{pre}/contact/">/ {t["contact"]}</a></div>'
            f'<div class="sf-col"><p class="sf-h">{t["h_social"]}</p>'
            f'<a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a><a href="{BEHANCE}" target="_blank" rel="noopener">Behance</a></div>'
            f'<div class="sf-col"><p class="sf-h">{t["h_contact"]}</p>'
            f'<a class="sf-mail" data-contact-file="/contato.txt" href="{pre}/contact/">{t["mail"]}</a>'
            f'<a href="{PHONE_WA}" target="_blank" rel="noopener">{PHONE_LABEL}</a></div>')
    cta = '' if is_contact else f'<a class="sf-cta" href="{pre}/contact/"><span data-mutate="in">{t["cta"]}</span></a>'
    poster = '' if is_project else (
        f'<div class="sf-poster" data-cutwords="{TAGWORDS[lang]}"><img class="sf-art" src="{POSTER_IMG}" alt="" loading="lazy" decoding="async">'
        f'<img class="sf-logo" data-tone-solo src="/assets/img/logo-pedrosalce-branco.png" alt="Pedro Salce" loading="lazy"></div>')
    return (f'<footer class="sf{" sf--compact" if is_project else ""}">'
            f'<div class="sf-top">{cta}<div class="sf-cols">{cols}</div></div>'
            f'{poster}'
            f'<div class="sf-base"><span>© 2026 {t["rights"]}</span>'
            f'<span class="sf-tag">{t["tag"]}</span>'
            f'<a href="#" class="sf-totop">{t["top"]}</a></div></footer>')


def next_project_html(name, lang):
    t = UI[lang]
    pre = '/en' if lang == 'en' else ''
    slug = page_path(name).strip('/').split('/')[-1]
    if slug not in PROJECT_ORDER:
        return ''
    nxt = PROJECT_ORDER[(PROJECT_ORDER.index(slug) + 1) % len(PROJECT_ORDER)]
    return (f'<nav class="pnext" aria-label="{t["next"]}">'
            f'<a class="pnext-go" href="{pre}/projects/{urllib.parse.quote(nxt)}/">'
            f'<span class="pnext-k">{t["next"]}</span>'
            f'<span class="pnext-t">{mix(lang, nxt, " data-mutate-hover")}</span>'
            f'<span class="pnext-img"><img src="{COVERS[nxt]}" alt="" loading="lazy" decoding="async" '
            f'style="view-transition-name:cover-{VT[nxt]}"></span></a>'
            f'<a class="pnext-all" href="{pre}/#projects">{t["all"]}</a></nav>')


def remove_component(soup, comp_class):
    """Remove todas as instâncias de um componente do Framer; devolve onde estava a primeira."""
    first = None
    for root in soup.select('.' + comp_class):
        c = root
        while c.parent is not None and c.parent.name != 'body' and not any(
                x.endswith('-container') for x in (c.get('class') or [])):
            c = c.parent
        if c.parent is None:
            continue
        if first is None:
            marker = soup.new_tag('span', attrs={'class': 'component-slot'})
            c.insert_before(marker)
            first = marker
        c.decompose()
    return first


# ---------- v2: sobre mim ----------
PROJ_CATS = {  # categorias de cada projeto (das páginas de projeto)
    'vidya': ['social media', 'branding'], 'cabeceo': ['tipografia'], 'somos': ['branding'],
    'só-meu': ['embalagem', 'branding'], 'cambará': ['identidade', 'UX'], 'japao': ['fotografia', 'filmmaking'],
}
CAT_EN = {'social media': 'social media', 'branding': 'branding', 'tipografia': 'typography', 'embalagem': 'packaging',
          'identidade': 'identity', 'UX': 'UX', 'fotografia': 'photography', 'filmmaking': 'filmmaking'}
COVERS = {  # slug -> imagem de capa (a mesma do topo de cada projeto)
    'vidya': '/assets/img/L8WuWYV5PIHhZUVl8rM03hQkiA.png', 'cabeceo': '/assets/img/jn2MbVztY20DbFg2Nte5d7UEbjY.png',
    'somos': '/assets/img/G01BP7kN4joJtKGjM7RuVOmO5Y.png', 'só-meu': '/assets/img/GQKAhrE5AAzJKH28ZuQoRg2q8U.png',
    'cambará': '/assets/img/3PF5bRzKtfsiBeCMnwBvYACvaA.png', 'japao': '/assets/img/oh3Vk7lBx0wCFASztZkv1f0blE.png',
}
# Títulos em tipografia mista: grotesca + Sentient itálico (só as duas do guia)
TITLES_MIX = {
    'pt': {'vidya': 'Vidya <em>Studio</em>', 'cabeceo': 'Cabe<em>ceo</em>', 'somos': 'Somos <em>Boutique Flats</em>',
           'só-meu': 'Só <em>Meu</em>', 'cambará': 'Cam<em>bará</em>', 'japao': 'Japão / <em>Korea</em>'},
    'en': {'vidya': 'Vidya <em>Studio</em>', 'cabeceo': 'Cabe<em>ceo</em>', 'somos': 'Somos <em>Boutique Flats</em>',
           'só-meu': 'Só <em>Meu</em>', 'cambará': 'Cam<em>bará</em>', 'japao': 'Japan / <em>Korea</em>'},
}
VT = {'vidya': 'vidya', 'cabeceo': 'cabeceo', 'somos': 'somos', 'só-meu': 'someu', 'cambará': 'cambara', 'japao': 'japao'}
LIST_UI = {'pt': {'grid': 'grade', 'list': 'lista', 'view': 'Ver projetos em'},
           'en': {'grid': 'grid', 'list': 'list', 'view': 'View projects as'}}


TAGWORDS = {'pt': 'Tudo|Pode|Ser|Qualquer|Coisa', 'en': 'Anything|Can|Be|Everything'}


SITE_URL = 'https://work.pedrosalce-studio.workers.dev'
SHARE = {
    'pt': {'desc': 'Portfólio de Pedro Salce, designer em São Paulo. Branding, tipografia, embalagem, UX, fotografia e filmmaking.',
           'projects': 'Projetos', 'contact': 'Contato', 'not_found': 'Página não encontrada',
           'pdesc': '{t}: {c}. Projeto de Pedro Salce.', 'locale': 'pt_BR'},
    'en': {'desc': 'Portfolio of Pedro Salce, a designer in São Paulo. Branding, typography, packaging, UX, photography and filmmaking.',
           'projects': 'Projects', 'contact': 'Contact', 'not_found': 'Page not found',
           'pdesc': '{t}: {c}. A project by Pedro Salce.', 'locale': 'en_US'},
}


LANG_SCRIPT = ('<script>(function(){try{var l=localStorage.getItem("ps-lang"),p=location.pathname,'
               'e=p==="/en"||p.indexOf("/en/")===0;'
               'if(l==="en"&&!e){location.replace("/en"+p+location.search+location.hash)}'
               'else if(l==="pt"&&e){location.replace((p.slice(3)||"/")+location.search+location.hash)}'
               'document.addEventListener("click",function(ev){var a=ev.target.closest&&ev.target.closest("a[hreflang]");'
               'if(a)localStorage.setItem("ps-lang",a.getAttribute("hreflang")==="en"?"en":"pt")})}catch(x){}})()</script>')


# Tradução dos textos que estão dentro das imagens (versão em inglês).
# Cada imagem tem uma ou mais áreas (em % da imagem: x0, y0, x1, y1). Passando o mouse
# (ou tocando) numa área, aparece um card com a tradução daquela peça.
# Tipos de linha: k = chamada pequena, t = título, l = frase de destaque,
# p = texto corrido, c = botão, pair = termo original + tradução.
_STORY = lambda *items: list(items)
IMG_CARDS = {
    # Somos: brand book
    'OkvHMFdIWYRYneSvLuUzQpfyU.png': [((0, 0, 100, 100), [
        ('pair', 'Logo principal', 'Primary logo'), ('pair', 'Ícone', 'Icon')])],
    'DGGgw85KQxxPSb0iBnOZmskZw.png': [((0, 0, 100, 100), [
        ('pair', 'Paleta de cores', 'Color palette'), ('pair', 'Maré', 'Tide'),
        ('pair', 'Onda', 'Wave'), ('pair', 'Duna', 'Dune')])],
    'Ui3vEOyVy5po1ICPm8vMVIFTFIE.png': [((0, 0, 100, 100), [
        ('pair', 'Tipografia principal', 'Primary typeface'), ('pair', 'Tipografia de apoio', 'Secondary typeface')])],
    's9qBvQylJ7AD6vFcd8jl8rjuibA.png': [((0, 0, 100, 100), [
        ('pair', 'Fauna', 'Fauna'), ('pair', 'Flora', 'Flora'), ('pair', 'Surfe', 'Surf')])],
    # Vidya: stories de aulas
    'F3YYP3ZiFZo8egeteaa3BPYWI.png': [
        ((6.2, 3.5, 34.6, 96.5), [
            ('k', 'Hot yoga, 02.04'), ('t', 'Moon Flow'),
            ('p', 'A practice inspired by the cycles of the moon and the energy of expansion. '
                  'Fluid, mindful movements to connect with your emotions and find clarity in the present moment.'),
            ('c', 'Book your mat')]),
        ((35.7, 3.5, 64.2, 96.5), [
            ('k', 'Hot yoga, 23.04'), ('t', 'Hanuman Flow'),
            ('p', 'A journey of strength, courage and devotion inspired by Hindu tradition. '
                  'Awaken your physical and mental confidence to overcome obstacles and surrender to the path ahead.')]),
        ((65.2, 3.5, 93.8, 96.5), [
            ('k', 'Special class, 20.03'), ('t', 'Hot Yoga Flow (Aries)'),
            ('l', 'The energy of beginnings gains intensity in the heat.'),
            ('p', 'A strong, challenging flow to channel your inner fire, awaken courage and trust the first step.'),
            ('c', 'Book your mat')]),
    ],
    'bY00HZDIJZWnCWjrMlclh9z4XJ0.png': [
        ((19.1, 4.4, 47.2, 95.6), [
            ('k', 'Special class, 20.05'), ('t', 'Hot Yoga Flow Gemini'),
            ('p', 'Explore the duality and versatility of the sign of Gemini. '
                  'A dynamic practice to stimulate curiosity and fluidity between body and mind.'),
            ('l', 'Balance your energy.')]),
        ((52.8, 4.4, 80.9, 95.6), [
            ('k', 'Special class, 10.05'), ('t', 'Parvati Flow'),
            ('p', 'A flow devoted to warm, feminine energy, celebrating Mother’s Day. '
                  'Connect with your ancestral strength through gentleness and balance.')]),
    ],
    # Cabeceo: artes em espanhol
    'kXY7nS42mNKEPY3NuWLhkv4EEGs.png': [
        ((0, 0, 100, 47), [('k', 'Spanish'), ('t', 'By a Head.'),
                           ('p', 'Por una Cabeza is a 1935 tango by Carlos Gardel.')]),
        ((0, 47, 100, 100), [('k', 'Spanish'), ('l', 'I want to see you one more time.')]),
    ],
    'vUN3JbFHPcBKAmNnDGyZ3bYR3w.png': [
        ((0, 0, 100, 100), [('k', 'Spanish'), ('l', 'Dance is a dialogue between two hearts.')]),
    ],
    '5dkfBFGkRfmxeZEk61lvfZgTzAM.png': [
        ((0, 0, 100, 100), [('k', 'Spanish'), ('t', 'Milonguera'),
                            ('p', 'A woman who dances tango at milongas, the traditional tango dance halls.')]),
    ],
    # Vidya: vídeos de stories (as áreas param antes da barra de controles do vídeo)
    'iyJC3GctqiS2m3tK04Y4x1Ukvc.mp4': [
        ((17.9, 9.3, 46.5, 86), [
            ('k', 'Hot yoga, 07.10'), ('t', 'Moon Flow (Moon in Aries)'),
            ('p', 'Under the moon in Aries, every pose becomes an invitation to confidence and expansion. '
                  'A practice to move body and mind with courage and lightness.')]),
        ((54.8, 9.3, 83.4, 86), [
            ('k', '21.11'), ('t', 'Hot Yoga Flow Sagittarius'), ('l', 'Fire, lightness and adventure'),
            ('p', 'The energy of Sagittarius invites us to expand, to trust and to live spontaneously. '
                  'A practice to light up new paths and celebrate life with optimism.')]),
    ],
    'KLC2zIBlYrsEWUxagSwa9dV70os.mp4': [
        ((36.4, 11.5, 63.6, 86), [
            ('k', '15.12 to 19.12'), ('t', 'Elements Challenge'),
            ('p', 'Five days, five flows, five ways to connect with'), ('l', 'what moves you.')]),
    ],
    # Só Meu: outdoor
    'QPJCoHmBXcFkjMo6oDmatGS0.png': [
        ((13.9, 27.6, 85.9, 63.2), [('k', 'Só Meu means “all mine”'), ('l', 'A moment all your own, full of flavor.')]),
    ],
    # Cambará: campanha
    '1zDK7TRYgApNVYzn3W0bzobpD4.png': [
        ((10.6, 14, 36.9, 86), [('t', 'A story that stays marked on the ground')]),
        ((38.4, 14, 64.6, 86), [('t', 'Collecting is an act of care')]),
    ],
    'Dqmn1wSpEab5kBVSIwpZqeO0nBM.png': [
        ((23.6, 13.8, 51.4, 80), [('t', 'Giving life to what was rejected')]),
        ((51.4, 11, 82.6, 81), [('t', 'Give it a new purpose'), ('t', 'See it from another angle')]),
    ],
    '960G0PHnjX5SF52e1WoqswNUUbY.png': [
        ((12, 8.3, 71, 78.7), [('t', 'Giving new meaning to what the world throws away')]),
    ],
    'mzJBqkoPhiCb9NiZXexrPt2leg.png': [
        ((0, 0, 50, 100), [('t', 'Thoughtless waste')]),
        ((50, 0, 100, 100), [('t', 'Collected by unseen people')]),
    ],
}


def cards_html(fname):
    import html as _h
    out = ''
    for (x0, y0, x1, y1), items in IMG_CARDS[fname]:
        body = ''
        for it in items:
            if it[0] == 'pair':
                body += f'<span class="tc-pair"><span class="tc-pt">{_h.escape(it[1])}</span><span class="tc-en">{_h.escape(it[2])}</span></span>'
            else:
                body += f'<span class="tc-{it[0]}">{_h.escape(it[1])}</span>'
        label = ' '.join(it[-1] for it in items)
        out += (f'<button type="button" class="tz" style="left:{x0}%;top:{y0}%;width:{x1 - x0}%;height:{y1 - y0}%" '
                f'aria-label="{_h.escape(label)}"><template class="tz-card">{body}</template></button>')
    return f'<span class="tzs">{out}</span>'


VIDEO_SIZES = {'KLC2zIBlYrsEWUxagSwa9dV70os.mp4': (1920, 1200), 'iyJC3GctqiS2m3tK04Y4x1Ukvc.mp4': (1920, 1200),
               'jndX5d4gpywkBblXFDpdlVtVhvM.mp4': (1556, 874)}
_SIZES = {}


def img_size(src):
    """Largura e altura reais de uma imagem do site (pelo arquivo)."""
    if not src:
        return None
    if 'framerusercontent.com/images/' in src:
        src = '/assets/img/' + src.split('/images/')[1].split('?')[0]
    if not src.startswith('/assets/'):
        return None
    if src not in _SIZES:
        try:
            from PIL import Image
            with Image.open(os.path.join(OUT, urllib.parse.unquote(src.split('?')[0]).lstrip('/'))) as im:
                _SIZES[src] = im.size
        except Exception:
            _SIZES[src] = None
    return _SIZES[src]


def head_tags(soup, name, lang):
    head = soup.head
    for t in head.find_all('meta'):
        k = t.get('property') or t.get('name') or ''
        if k.startswith(('og:', 'twitter:')) or k in ('description', 'theme-color', 'color-scheme'):
            t.decompose()
    for t in head.find_all('link'):
        if any(r in ('icon', 'apple-touch-icon', 'shortcut', 'manifest', 'canonical') for r in (t.get('rel') or [])):
            t.decompose()
    sh = SHARE[lang]
    path = page_path(name)
    base = name[4:] if name.startswith('en__') else ('index' if name == 'en' else name)
    m = re.fullmatch(r'projects__(.+)', base)
    title, desc, img = 'Pedro Salce', sh['desc'], f'/assets/brand/og-{lang}.jpg'
    if m and m.group(1) in TITLES[lang]:
        sl = m.group(1)
        cats = PROJ_CATS[sl] if lang == 'pt' else [CAT_EN[c] for c in PROJ_CATS[sl]]
        title = f'{TITLES[lang][sl]} | Pedro Salce'
        desc = sh['pdesc'].format(t=TITLES[lang][sl], c=', '.join(cats))
        img = f'/assets/brand/og-{VT[sl]}.jpg'
    elif base == 'projects':
        title = f'{sh["projects"]} | Pedro Salce'
    elif base == 'contact':
        title = f'{sh["contact"]} | Pedro Salce'
    elif base == '404':
        title = f'{sh["not_found"]} | Pedro Salce'
    url = SITE_URL + urllib.parse.quote(('/en' if lang == 'en' else '') + path if base != '404' else '/')
    if head.title is None:
        head.append(soup.new_tag('title'))
    head.title.string = title
    tags = (f'<meta name="description" content="{desc}">'
            f'<meta name="theme-color" content="#000000">'
            f'<meta name="color-scheme" content="dark">'
            f'<link rel="canonical" href="{url}">'
            f'<link rel="icon" href="/favicon.ico" sizes="48x48">'
            f'<link rel="icon" type="image/png" sizes="32x32" href="/assets/brand/icon-32.png">'
            f'<link rel="icon" type="image/png" sizes="192x192" href="/assets/brand/icon-192.png">'
            f'<link rel="apple-touch-icon" href="/assets/brand/icon-180.png">'
            f'<link rel="manifest" href="/site.webmanifest">'
            f'<meta property="og:type" content="website">'
            f'<meta property="og:site_name" content="Pedro Salce">'
            f'<meta property="og:locale" content="{sh["locale"]}">'
            f'<meta property="og:title" content="{title}">'
            f'<meta property="og:description" content="{desc}">'
            f'<meta property="og:url" content="{url}">'
            f'<meta property="og:image" content="{SITE_URL}{img}">'
            f'<meta property="og:image:width" content="1200">'
            f'<meta property="og:image:height" content="630">'
            f'<meta property="og:image:alt" content="Pedro Salce">'
            f'<meta name="twitter:card" content="summary_large_image">'
            f'<meta name="twitter:title" content="{title}">'
            f'<meta name="twitter:description" content="{desc}">'
            f'<meta name="twitter:image" content="{SITE_URL}{img}">')
    for t in list(BeautifulSoup(tags, 'html.parser').contents):
        head.append(t)


def mix(lang, slug, attrs=''):
    return f'<span class="tmix"{attrs}>{TITLES_MIX[lang].get(slug, TITLES[lang].get(slug, slug))}</span>'


def projects_list_html(lang):
    pre = '/en' if lang == 'en' else ''
    u = LIST_UI[lang]
    rows = ''
    for i, sl in enumerate(PROJECT_ORDER):
        cats = PROJ_CATS[sl] if lang == 'pt' else [CAT_EN[c] for c in PROJ_CATS[sl]]
        rows += (f'<li><a class="pl-row" href="{pre}/projects/{urllib.parse.quote(sl)}/" data-cover="{COVERS[sl]}">'
                 f'<span class="pl-t">{mix(lang, sl, " data-mutate-hover")}</span>'
                 f'<span class="pl-c">{" / ".join(cats)}</span>'
                 f'<span class="pl-thumb" aria-hidden="true"><img src="{COVERS[sl]}" alt="" loading="lazy" decoding="async"></span></a></li>')
    return (f'<div class="pv" role="group" aria-label="{u["view"]}">'
            f'<button type="button" class="pv-b" data-view="grid" aria-pressed="true">{u["grid"]}</button>'
            f'<span aria-hidden="true">/</span>'
            f'<button type="button" class="pv-b" data-view="list" aria-pressed="false">{u["list"]}</button></div>'
            f'<ul class="pl">{rows}</ul>'
            f'<span class="pl-float" aria-hidden="true"><img src="{COVERS[PROJECT_ORDER[0]]}" alt="" decoding="async"></span>')
ABOUT = {
    'pt': {'title': 'quem s<span class="brand-em">ou eu?</span>', 'tag': 'Tudo<em class="brand-em">Pode</em>SerQualquerCoisa',
           'map': 'uma coisa leva a <span class="brand-em">outra</span>', 'now': 'agora em São Paulo,',
           'hint': 'passe o mouse ou toque para ver as conexões'},
    'en': {'title': 'who a<span class="brand-em">m i?</span>', 'tag': 'Anything<em class="brand-em">Can</em>BeEverything',
           'map': 'one thing leads to <span class="brand-em">another</span>', 'now': 'now in São Paulo,',
           'hint': 'hover or tap to see the connections'},
}
PORTRAIT = '/assets/img/retrato-web.jpg'
BALLOONS = '/assets/img/baloes-recorte-2.jpg'
NEWSPAPER = '/assets/img/0iqsZX4C22t0HfsO0cTWRbQjh4.png'


WORK_LABEL = {'pt': 'meu <em>trabalho</em>', 'en': 'my <em>work</em>'}


def work_band_html(lang):
    """Faixa 'meu trabalho': as palavras-chave passam devagar, como uma tira de jornal."""
    cats = []
    for sl in PROJECT_ORDER:
        for c in PROJ_CATS[sl]:
            c = CAT_EN[c] if lang == 'en' else c
            if c not in cats:
                cats.append(c)
    words = ''.join(f'<li class="wb-w{" wb-w--i" if i % 2 else ""}">{c}</li><li class="wb-s" aria-hidden="true">/</li>'
                    for i, c in enumerate(cats))
    group = lambda hidden: f'<ul class="wb-g"{" aria-hidden=\"true\"" if hidden else ""}>{words}{words}</ul>'
    return (f'<div class="wb"><h2 class="wb-label tmix">{WORK_LABEL[lang]}</h2>'
            f'<div class="wb-track">{group(False)}{group(True)}</div></div>')


def about_html(lang, body_text):
    a = ABOUT[lang]
    pre = '/en' if lang == 'en' else ''
    cats = []
    for sl in PROJECT_ORDER:
        for c in PROJ_CATS[sl]:
            if c not in cats:
                cats.append(c)
    cat_nodes = ''.join(
        f'<button type="button" class="cx-node cx-cat" data-cat="{c}">{CAT_EN[c] if lang == "en" else c}</button>' for c in cats)
    proj_nodes = ''.join(
        f'<a class="cx-node cx-proj" data-proj="{sl}" data-cats="{"|".join(PROJ_CATS[sl])}" '
        f'href="{pre}/projects/{urllib.parse.quote(sl)}/"><span class="cx-name">{TITLES[lang][sl]}</span>'
        f'<span class="cx-cut" aria-hidden="true"><img src="{COVERS.get(sl, "")}" alt="" loading="lazy" decoding="async"></span></a>'
        for sl in PROJECT_ORDER)
    return (f'<section id="about" class="ab" data-framer-name="About">'
            f'<img class="ab-bg" src="{NEWSPAPER}" alt="" aria-hidden="true" loading="lazy">'
            f'<div class="ab-grid">'
            f'<figure class="ab-portrait" data-strips="7"><img src="{PORTRAIT}" alt="Pedro Salce" loading="lazy" decoding="async">'
            f'<span class="ab-float" aria-hidden="true"><img src="{BALLOONS}" alt="" loading="lazy" decoding="async"></span></figure>'
            f'<div class="ab-text">'
            f'<h2 class="ab-title" data-mutate="in">{a["title"]}</h2>'
            f'<p class="ab-tag" data-mutate="in">{a["tag"]}</p>'
            f'<p class="ab-body">{body_text}</p>'
            f'<p class="ab-now" data-now><span class="ab-now-a">{a["now"]} <time>--:--</time></span><span class="ab-now-b" aria-hidden="true"></span></p>'
            f'</div></div>'
            f'{work_band_html(lang)}</section>')


def asset_version(rel):
    """Hash curto do arquivo: muda o link quando o arquivo muda (o navegador não usa cópia velha)."""
    import hashlib
    with open(os.path.join(OUT, rel.lstrip('/')), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()[:8]


def appear_kind(cfg):
    """Config do Framer -> ('up' | 'zoom', atraso em s)."""
    init = cfg['initial']
    delay = cfg['animate'].get('transition', {}).get('delay', 0) or 0
    return ('zoom' if init.get('scale', 1) != 1 else 'up'), delay


def page_url(name):
    """'en__projects__cabeceo' -> https://.../en/projects/cabeceo"""
    if name == 'index':
        return BASE
    return BASE + '/'.join(urllib.parse.quote(p) for p in name.split('__'))


def out_path(name):
    if name in ('404', 'en__404'):
        return os.path.join(OUT, '404.html' if name == '404' else 'en/404.html')
    if name == 'index':
        return os.path.join(OUT, 'index.html')
    return os.path.join(OUT, *name.split('__'), 'index.html')


def local_site_path(abs_url):
    """URL do site original -> caminho absoluto no site novo (com barra final)."""
    u = urllib.parse.urlsplit(abs_url)
    path = urllib.parse.unquote(u.path).strip('/')
    new = '/' + (path + '/' if path else '')
    if path in ('404', 'en/404'):
        new = '/' + path
    new = urllib.parse.quote(new)
    return new + ('#' + u.fragment if u.fragment and u.fragment != 'hero' else '')


def rewrite_asset_urls(text):
    def img(m):
        return '/assets/img/' + m.group(1)
    text = re.sub(r'https://framerusercontent\.com/images/([A-Za-z0-9_-]+\.(?:png|jpe?g|gif|webp|svg))(?:\?[^"\'\s),]*)?', img, text)
    text = re.sub(r'https://framerusercontent\.com/assets/([A-Za-z0-9_-]+\.mp4)(?:\?[^"\'\s),]*)?', r'/assets/video/\1', text)
    text = re.sub(r'https://framerusercontent\.com/(?:third-party-)?assets/(?:[A-Za-z0-9_/-]+/)?([A-Za-z0-9_-]+\.woff2?)', r'/assets/fonts/\1', text)
    text = re.sub(r'https://fonts\.gstatic\.com/(?:[A-Za-z0-9_./-]+/)?([A-Za-z0-9_-]+\.woff2?)', r'/assets/fonts/\1', text)
    return text


def build(name):
    html = open(os.path.join(RENDERED, name + '.html'), encoding='utf-8').read()
    soup = BeautifulSoup(html, 'html.parser')
    url = page_url(name)

    # 0. Parâmetros das animações de entrada (antes de remover os scripts)
    appear = {}
    tag = soup.find('script', id='__framer__appearAnimationsContent')
    if tag and tag.string:
        appear = json.loads(tag.string)

    # 1. Tudo que é runtime do Framer, analytics e badge
    for s in soup.find_all('script'):
        s.decompose()
    for l in soup.find_all('link'):
        rel = ' '.join(l.get('rel') or [])
        href = l.get('href') or ''
        if rel in ('modulepreload', 'preconnect', 'dns-prefetch', 'preload') and ('framer' in href or 'gstatic' in href or 'fonts.googleapis' in href):
            l.decompose()
    for sel in ['#__framer-badge-container', '#__framer-editorbar', '#__framer-editorbar-container']:
        for e in soup.select(sel):
            e.decompose()
    for m in soup.find_all('meta'):
        if m.get('name') == 'generator' or 'framerusercontent.com/sites' in (m.get('content') or ''):
            m.decompose()
    for c in soup.find_all(string=lambda t: isinstance(t, Comment)):
        if c.strip() not in ('$', '/$'):
            continue
        c.extract()

    # 1b. Animações de entrada: o estado inicial do Framer sai do HTML e vira um
    #     atributo data-fx; o fx.css + site.js fazem a animação.
    for e in soup.find_all(style=True):
        st = e['style']
        st2 = re.sub(r'opacity:\s*0(?:\.001)?\s*;\s*transform:\s*[^;]*;?', '', st)
        st2 = re.sub(r'opacity:\s*0\.001\s*;?', '', st2)
        if st2 == st:
            continue
        e['style'] = st2.strip()
        aid = e.get('data-framer-appear-id')
        if aid and aid in appear:
            kind, delay = appear_kind(appear[aid].get('default') or next(iter(appear[aid].values())))
            e['data-fx'] = kind
            if delay:
                e['style'] = (e['style'] + f';--fx-delay:{delay}s').lstrip(';')
        else:
            e['data-fx'] = 'reveal'  # aparece ao entrar na tela

    # 1c. Parallax: removido (competia com a entrada da home e criava sobreposições).
    #     As velocidades medidas no original continuam em PARALLAX, caso volte.
    for l in soup.find_all('link', href=True):
        if 'unpkg.com' in l['href']:
            l.decompose()

    # 2. Imagens: um arquivo local por imagem, sem srcset do CDN
    for img in soup.find_all('img'):
        for a in ('srcset', 'sizes'):
            if img.has_attr(a):
                del img[a]
        img['decoding'] = 'async'

    # 3. Links internos -> caminhos absolutos do site novo
    for a in soup.find_all('a', href=True):
        h = a['href']
        if h.startswith(('http://', 'https://', 'mailto:', 'tel:', '#')) and not h.startswith(BASE):
            continue
        a['href'] = local_site_path(urllib.parse.urljoin(url, h))
    for l in soup.find_all('link', href=True):
        if l['href'].startswith(BASE):
            l['href'] = local_site_path(l['href'])
    for m in soup.find_all('meta', content=True):
        if m['content'].startswith(BASE):
            m['content'] = local_site_path(m['content'])

    # 4. Vídeos locais: garantir atributos de reprodução automática
    for v in soup.find_all('video'):
        for a in ('autoplay', 'muted', 'loop', 'playsinline'):
            if v.has_attr(a):
                v[a] = ''

    # 5. Vimeo: o Framer monta o player via JS; aqui vira iframe direto
    for box in soup.select('.framer-vimeo'):
        box.clear()
        iframe = soup.new_tag('iframe', src=f'https://player.vimeo.com/video/{VIMEO_ID}?autopause=0&controls=1&title=0&byline=0&portrait=0',
                              allow='autoplay; fullscreen; picture-in-picture', allowfullscreen='', loading='lazy',
                              title='Vimeo', style='width:100%;height:100%;border:0;display:block')
        box.append(iframe)

    # 6. Barra de navegação que aparece ao rolar: começa visível
    for nav in soup.select('[data-framer-name="Desktop"].framer-139cggx'):
        nav['style'] = re.sub(r'opacity:\s*0;?\s*', '', nav.get('style', ''))
        nav['style'] = re.sub(r'transform:\s*translateY\(-150px\);?', '', nav['style'])
        nav['data-scroll-nav'] = ''
    # Cursor personalizado: o Framer só o cria depois de carregar; aqui o site.js cria
    soup.body['data-cursor'] = ''   # a bolinha é o cursor em todo o site

    # 7. Seletor de idioma
    en = name == 'en' or name.startswith('en__')
    for sel in soup.select('.framer-locale-picker select'):
        sel['data-lang-picker'] = ''
        sel.clear()
        for val, label in (('default', 'português'), ('YDaQfOusU', 'english')):
            o = soup.new_tag('option', value=val)
            o.string = label
            if (val != 'default') == en:
                o['selected'] = ''
            sel.append(o)

    # 8. Formulário de contato: sem servidor, abre o e-mail do visitante já preenchido
    #    (site.js). Para trocar por um serviço de formulário, mude action/method aqui.
    for form in soup.find_all('form'):
        form['name'] = 'contato'
        form['method'] = 'GET'
        form['action'] = '#'
        form['data-contact-file'] = CONTACT_FILE
        for a in ('data-netlify', 'netlify-honeypot'):
            if form.has_attr(a):
                del form[a]
        for i in form.find_all('input', attrs={'name': 'framer-noscript'}):
            i.decompose()
    for t in soup.find_all(string=re.compile('Enable JavaScript to submit this form')):
        p = t.parent
        p.decompose() if p and p.name not in ('form', 'body') else t.extract()

    # 8b. Cards de projeto: overlay com o nome
    lang = 'en' if en else 'pt'
    for a in soup.find_all('a', href=True):
        m = re.fullmatch(r'(?:/en)?/projects/([^/]+)/', urllib.parse.unquote(a['href']))
        if not m or not a.find('img'):
            continue
        a['class'] = (a.get('class') or []) + ['pcard']
        ov = soup.new_tag('span', attrs={'class': 'pcard-ov', 'aria-hidden': 'true'})
        t = soup.new_tag('span', attrs={'class': 'pcard-title'})
        t.append(BeautifulSoup(mix(lang, m.group(1), ' data-mutate-hover'), 'html.parser'))
        if m.group(1) in PROJ_CATS:
            cats = PROJ_CATS[m.group(1)] if lang == 'pt' else [CAT_EN[c] for c in PROJ_CATS[m.group(1)]]
            cat = soup.new_tag('span', attrs={'class': 'pcard-cat'})
            cat.string = ' / '.join(cats)
            t.append(cat)
        ov.append(t)
        if m.group(1) in VT:
            cimg = a.find('img')
            cimg['style'] = (cimg.get('style', '').rstrip(';') + ';view-transition-name:cover-' + VT[m.group(1)])
        a.append(ov)
        if not a.get('aria-label'):
            a['aria-label'] = TITLES[lang].get(m.group(1), m.group(1))

    # 8c. Menu, rodapé e botões: classes para os hovers do fx.css
    for group in soup.select('[data-framer-name="NAv"]'):
        group['class'] = (group.get('class') or []) + ['navgroup']
    for a in soup.select('a.framer-6d5YE'):
        in_nav = a.find_parent(attrs={'data-framer-name': 'NAv'}) is not None
        a['class'] = a['class'] + (['navlink'] if in_nav else ['footlink'])
        if in_nav:
            for p in a.find_all('p'):
                if p.get_text(strip=True) == '/':
                    p['class'] = (p.get('class') or []) + ['nav-slash']
                    break
    for a in soup.select('a.framer-Xt59g'):
        a['class'] = a['class'] + ['btn-slash']

    # 8f. Página Projetos: sem a busca genérica do template (6 projetos)
    for w in soup.select('.framer-form-text-input'):
        if w.find('input', attrs={'placeholder': re.compile('Search')}):
            w.decompose()

    # 8g. Títulos com a regra da marca: grotesca + itálico serifado
    for p in soup.find_all('p'):
        txt = p.get_text().strip()
        prev = p.find_previous('p')
        prev_txt = prev.get_text().strip() if prev else ''
        if (txt, prev_txt) in (('conversar?', 'vamos'), ('talk?', "let's")):
            p.string = ''
            em = soup.new_tag('span', attrs={'class': 'brand-em'})
            em.string = txt
            p.append(em)
        elif txt == 'who am i?':
            # mesma quebra do português ("quem s" + itálico "ou eu?")
            p.string = 'who a'
            em = soup.new_tag('span', attrs={'class': 'brand-em'})
            em.string = 'm i?'
            p.append(em)
        elif txt in ('contato', 'contact') and p.get('class') == ['framer-text'] and 'font-size' in (p.get('style') or ''):
            # título grande da home, igual ao da página de contato: con + itálico
            p.string = 'con'
            em = soup.new_tag('span', attrs={'class': 'brand-em brand-em--ink'})
            em.string = txt[3:]
            p.append(em)
    for sp in soup.find_all('span', string=re.compile(r'^ou eu\?$')):
        sp['class'] = (sp.get('class') or []) + ['brand-em']   # azul exato da marca
    for b in soup.select('form button[type="submit"]'):
        b['class'] = (b.get('class') or []) + ['brand-btn']

    # 8h. 404 bilíngue
    if name in ('404', 'en__404'):
        for t in soup.find_all(string=re.compile(r'^\s*Page not found\s*$')):
            t.replace_with('Página não encontrada / Page not found')
        for t in soup.find_all(string=re.compile(r'^\s*Back Home\s*$')):
            t.replace_with('voltar para a home')

    # 8i. Frase da marca em imagem: versão do idioma certo (o Framer usava a PT na home EN)
    TAG_PT, TAG_EN = 'Cll0BxvVGVKiJwBk6X6YqXLCbw.png', 'LCxdB3STXXhpnUqVm8jz7fDE2Y.png'
    for img in soup.find_all('img', src=True):
        src = img['src']
        if en and TAG_PT in src:
            img['src'] = src.replace(TAG_PT, TAG_EN)
        elif not en and TAG_EN in src:
            img['src'] = src.replace(TAG_EN, TAG_PT)
        if TAG_PT in img['src'] or TAG_EN in img['src']:
            img['alt'] = 'AnythingCanBeEverything' if en else 'TudoPodeSerQualquerCoisa'

    # 8j. v2: sobre mim novo (home)
    if soup.body.get('data-page') == 'home' or name in ('index', 'en'):
        for a in soup.find_all('a', class_='pcard'):
            m = re.fullmatch(r'(?:/en)?/projects/([^/]+)/', urllib.parse.unquote(a['href']))
            img = a.find('img')
            if m and img is not None and m.group(1) not in COVERS:
                COVERS[m.group(1)] = re.sub(r'\?.*$', '', img['src'])
        secs = soup.find_all(attrs={'data-framer-name': 'About'})
        if secs:
            body = max((p.get_text(' ', strip=True) for p in secs[0].find_all('p')), key=len)
            # uma versão só para todos os tamanhos de tela
            for w in secs[0].find_parents('div', class_='ssr-variant'):
                w['class'] = [c for c in w['class'] if not c.startswith('hidden-')]
            for extra in secs[1:]:
                wrap = extra.find_parent('div', class_='ssr-variant')
                (wrap if wrap is not None and len(wrap.find_all(attrs={'data-framer-name': True})) <= 
                 len(extra.find_all(attrs={'data-framer-name': True})) + 1 else extra).decompose()
            secs[0].replace_with(BeautifulSoup(about_html('en' if en else 'pt', body), 'html.parser'))

    # 8k. v2: páginas de projeto e lista de projetos
    lang_k = 'en' if en else 'pt'
    mproj = re.fullmatch(r'(?:en__)?projects__(.+)', name)
    if mproj and mproj.group(1) in TITLES[lang_k]:
        slug = mproj.group(1)
        for ptx in soup.find_all('p', class_='framer-text'):
            if ptx.get_text(strip=True) == TITLES[lang_k][slug] and ptx.find_parent(class_=re.compile('q9t1sx')):
                ptx.clear()
                ptx.append(BeautifulSoup(mix(lang_k, slug), 'html.parser'))
                ptx['class'] = ptx['class'] + ['ptitle']
                ptx['data-mutate'] = 'in'
        # Enquadramento: cada imagem do projeto aparece inteira, na proporção dela
        for box in soup.find_all('div', attrs={'data-framer-name': 'Image'}):
            if box.find_parent(attrs={'data-framer-name': 'Hero'}) is not None:
                continue
            bimg = box.find('img')
            wh = img_size(bimg.get('src')) if bimg is not None else None
            if not wh:
                continue
            w, h = wh
            st = f'aspect-ratio:{w}/{h};height:auto'
            if h > w * 1.05:   # vertical: limita a altura à tela e centraliza
                st += f';width:min(100%,calc(88vh*{w}/{h}));justify-self:center;margin-inline:auto'
            box['style'] = (box.get('style', '').rstrip(';') + ';' + st).lstrip(';')
            box['data-fit'] = 'natural'
            fname = bimg.get('src', '').split('/')[-1].split('?')[0]
            if lang_k == 'en' and fname in IMG_CARDS:
                pins = cards_html(fname)
                box['data-tr'] = ''
                box.append(BeautifulSoup(pins, 'html.parser'))
                bimg['alt'] = (bimg.get('alt') or '') + ' (' + ' '.join(it[-1] for _r, its in IMG_CARDS[fname] for it in its) + ')'
        for vbox in soup.find_all('div', attrs={'data-framer-name': 'Project Video'}):
            vid = vbox.find('video')
            vname = (vid.get('src') or '').split('/')[-1] if vid is not None else ''
            vwh = VIDEO_SIZES.get(vname)
            if vwh:
                vbox['style'] = (vbox.get('style', '').rstrip(';') + f';aspect-ratio:{vwh[0]}/{vwh[1]};height:auto').lstrip(';')
                vbox['data-fit'] = 'natural'
                if lang_k == 'en' and vname in IMG_CARDS:
                    vbox['data-tr'] = ''
                    vbox.append(BeautifulSoup(cards_html(vname), 'html.parser'))
        hero = soup.find(attrs={'data-framer-name': 'Hero'})
        if hero is not None and hero.find('img') is not None:
            wh = img_size(hero.find('img').get('src'))
            if wh:
                hero['style'] = (hero.get('style', '').rstrip(';') +
                                 f';height:auto;aspect-ratio:{wh[0]}/{wh[1]};max-height:88svh').lstrip(';')
                hero['data-fit'] = 'natural'
        if hero is not None and hero.find('img') is not None:
            himg = hero.find('img')
            himg['style'] = himg.get('style', '').rstrip(';') + ';view-transition-name:cover-' + VT[slug]
    if mproj and lang_k == 'en' and soup.find(attrs={'data-tr': True}) is not None:
        # aviso incorporado ao texto do projeto, logo abaixo da descrição
        for d in soup.find_all('div', class_='framer-7y39am'):
            note = BeautifulSoup(
                '<p class="tr-note"><span class="tr-note-d">Hover over the images to read them in English.</span>'
                '<span class="tr-note-m">Tap the images to read them in English.</span></p>', 'html.parser')
            d.append(note)
        soup.body.append(BeautifulSoup('<div class="tr-card" role="tooltip" aria-hidden="true"></div>', 'html.parser'))
    if name in ('projects', 'en__projects'):
        grid = soup.select_one('.framer-4onkqf')
        if grid is not None:
            grid['class'] = grid['class'] + ['pgrid']
            grid.insert_before(BeautifulSoup(projects_list_html(lang_k), 'html.parser'))

    # 8l. Cabeçalho: título, descrição, imagem de compartilhamento e ícones próprios
    head_tags(soup, name, 'en' if en else 'pt')

    # 8m. Idioma: nas páginas em inglês, todo link interno continua em inglês
    #     (só o seletor PT/EN, marcado com hreflang, troca de idioma)
    if en:
        for a in soup.find_all('a', href=True):
            h = a['href']
            if (h.startswith('/') and not h.startswith(('/en/', '/assets/', '//')) and h != '/en'
                    and not a.get('hreflang')):
                a['href'] = '/en' + h
    # lembra a escolha de idioma: quem escolheu inglês volta para o inglês ao abrir um link em português
    soup.head.insert(0, BeautifulSoup(LANG_SCRIPT, 'html.parser'))

    # 8e. Menu e rodapé próprios (substituem os do Framer)
    lang_ = 'en' if en else 'pt'
    remove_component(soup, 'framer-0HLq9')
    soup.body.insert(0, BeautifulSoup(header_html(name, lang_), 'html.parser'))
    slot = remove_component(soup, 'framer-edzAn')
    if name not in ('404', 'en__404'):
        extra = next_project_html(name, lang_) + footer_html(name, lang_)
        # sempre na largura total: no fim de #main, fora das colunas do Framer
        if slot is not None:
            slot.decompose()
        soup.select_one('#main').append(BeautifulSoup(extra, 'html.parser'))

    # Identifica a página no <body> (para CSS específico de página)
    base = name[4:] if name.startswith('en__') else ('index' if name == 'en' else name)
    soup.body['data-page'] = base.split('__')[0] if base != 'index' else 'home'

    # 8d. Entrada da home: só o GIF; ao rolar, a tela fica parada, o GIF desfoca
    #     e o logo aparece no centro. Depois a rolagem segue normalmente.
    if soup.body['data-page'] == 'home':
        hero = soup.select_one('.framer-1iylh33')
        if hero is not None:
            pin = soup.new_tag('div', attrs={'class': 'intro-pin'})
            hero.wrap(pin)
            for img in hero.find_all('img'):
                src = img.get('src', '')
                if '.gif' in src:
                    img['class'] = (img.get('class') or []) + ['intro-gif']
                    img['loading'] = 'eager'
                elif 'QK45MYVD5FY9TwdKWmEldbFdVuU' in src:
                    box = img.find_parent(attrs={'data-framer-name': 'Subtext'})
                    if box is not None:
                        box['class'] = (box.get('class') or []) + ['intro-old-logo']
                        if box.has_attr('data-fx'):
                            del box['data-fx']
            logo = BeautifulSoup('<div class="intro-logo"><img src="/assets/img/logo-pedrosalce-branco.png" '
                                 'alt="Pedro Salce" width="1780" height="808" decoding="async"></div>', 'html.parser')
            hero.append(logo)

    # 9. Estilos e scripts do site novo
    head = soup.head
    head.insert(0, BeautifulSoup('<script>if(!matchMedia("(prefers-reduced-motion: reduce)").matches)'
                                 'document.documentElement.classList.add("fx")</script>', 'html.parser'))
    for href in ('/assets/js/vendor/lenis.css', '/assets/css/fx.css', '/assets/css/brand.css', '/assets/css/v2.css'):
        head.append(soup.new_tag('link', rel='stylesheet', href=f'{href}?v={asset_version(href)}'))
    for src in ('/assets/js/vendor/lenis.min.js', '/assets/js/site.js', '/assets/js/v2.js'):
        soup.body.append(soup.new_tag('script', src=f'{src}?v={asset_version(src)}', defer=''))

    out = rewrite_asset_urls(str(soup))
    # restos do Framer que não fazem sentido fora dele
    out = out.replace('https://www.framer.com', '#').replace('https://framer.com', '#')
    os.makedirs(os.path.dirname(out_path(name)), exist_ok=True)
    open(out_path(name), 'w', encoding='utf-8').write(out)
    left = sorted(set(re.findall(r'https://(?:framerusercontent\.com|fonts\.gstatic\.com|events\.framer\.com)[^\s"\'<>)]*', out)))
    return left


def build_thanks():
    """Página de confirmação do formulário, feita a partir da 404 (mesmo visual)."""
    for src, dst, title, sub in (('404.html', 'obrigado/index.html', 'obrigado!', 'Mensagem enviada'),
                                 ('en/404.html', 'en/obrigado/index.html', 'thanks!', 'Message sent')):
        s = open(os.path.join(OUT, src), encoding='utf-8').read()
        s = s.replace('>Página não encontrada · Page not found<', '>' + sub + '<').replace('>404<', '>' + title + '<', 1)
        s = s.replace('>voltar para a home<', '>' + ('voltar para a home' if 'obrigado/' == dst[:9] else 'back to home') + '<')
        os.makedirs(os.path.dirname(os.path.join(OUT, dst)), exist_ok=True)
        open(os.path.join(OUT, dst), 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    import shutil
    SKIP = ('legal__', 'en__legal__', 'page', 'en__page')  # páginas de template do Framer
    for d in ('legal', 'page', 'en/legal', 'en/page'):
        shutil.rmtree(os.path.join(OUT, d), ignore_errors=True)
    for f in sorted(glob.glob(os.path.join(RENDERED, '*.html'))):
        n = os.path.basename(f)[:-5]
        if n.startswith(SKIP[:2]) or n in SKIP[2:]:
            continue
        left = build(n)
        print(f'{n:32s} -> {os.path.relpath(out_path(n), OUT)}', ('RESTOU: ' + str(left[:3])) if left else '')
    shutil.rmtree(os.path.join(OUT, 'obrigado'), ignore_errors=True)
    shutil.rmtree(os.path.join(OUT, 'en', 'obrigado'), ignore_errors=True)
    # A página de projetos saiu: o catálogo fica na home. Links antigos levam até ele.
    for d, target in (('projects', '/#projects'), ('en/projects', '/en/#projects')):
        open(os.path.join(OUT, d, 'index.html'), 'w', encoding='utf-8').write(
            '<!doctype html><html><head><meta charset="utf-8"><meta name="robots" content="noindex">'
            f'<meta http-equiv="refresh" content="0; url={target}"><link rel="canonical" href="{SITE_URL}{target.split("#")[0]}">'
            f'<script>location.replace("{target}")</script><title>Pedro Salce</title></head>'
            f'<body style="background:#000"><a href="{target}" style="color:#fff">Pedro Salce</a></body></html>')
