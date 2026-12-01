"""Monta a cópia estática a partir das páginas renderizadas do Framer.

Entrada: raw/rendered/*.html  (DOM final de cada página, já com tudo carregado)
Saída:   site/  (uma pasta por URL, com index.html, e assets locais)
"""
import glob
import os
import re
import urllib.parse

from bs4 import BeautifulSoup, Comment

BASE = 'https://pedrosalce.framer.website/'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDERED = os.path.join(ROOT, 'fonte-framer/html')  # HTML do servidor: tem os layouts desktop, tablet e mobile
OUT = os.path.join(ROOT, 'site')
VIMEO_ID = '1215657582'
_REND = os.path.join(ROOT, 'fonte-framer/renderizado')
CURSOR_PAGES = {os.path.basename(f)[:-5]: 'framer-1hohkz2' in open(f, encoding='utf-8').read()
                for f in glob.glob(os.path.join(_REND, '*.html'))}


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

    # 1b. Estados iniciais das animações de entrada: sem o runtime, ficariam invisíveis.
    #     Ficam no estado final; os parâmetros originais estão guardados em animacoes/.
    for e in soup.find_all(style=True):
        st = e['style']
        st2 = re.sub(r'opacity:\s*0(?:\.001)?\s*;\s*transform:\s*[^;]*;?', '', st)
        st2 = re.sub(r'opacity:\s*0\.001\s*;?', '', st2)
        if st2 != st:
            e['style'] = st2.strip()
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
    if CURSOR_PAGES.get(name):
        soup.body['data-cursor'] = ''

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

    # 8. Formulário de contato (Netlify Forms)
    for form in soup.find_all('form'):
        form['name'] = 'contato'
        form['method'] = 'POST'
        form['action'] = '/obrigado/' if not name.startswith('en') else '/en/obrigado/'
        form['data-netlify'] = 'true'
        form['netlify-honeypot'] = 'website'
        hidden = soup.new_tag('input', type='hidden', attrs={'name': 'form-name', 'value': 'contato'})
        form.insert(0, hidden)
        for i in form.find_all('input', attrs={'name': 'framer-noscript'}):
            i.decompose()
    for t in soup.find_all(string=re.compile('Enable JavaScript to submit this form')):
        p = t.parent
        p.decompose() if p and p.name not in ('form', 'body') else t.extract()

    # 9. Script do site novo
    js = soup.new_tag('script', src='/assets/js/site.js', defer='')
    soup.body.append(js)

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
        s = s.replace('>Page not found<', '>' + sub + '<').replace('>404<', '>' + title + '<', 1)
        os.makedirs(os.path.dirname(os.path.join(OUT, dst)), exist_ok=True)
        open(os.path.join(OUT, dst), 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    for f in sorted(glob.glob(os.path.join(RENDERED, '*.html'))):
        n = os.path.basename(f)[:-5]
        left = build(n)
        print(f'{n:32s} -> {os.path.relpath(out_path(n), OUT)}', ('RESTOU: ' + str(left[:3])) if left else '')
    build_thanks()
