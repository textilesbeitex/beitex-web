#!/usr/bin/env python3
"""SEO para textilesbeitex.mx.

Post-proceso idempotente: se corre sobre la carpeta YA construida del sitio
(la que se sube al repo beitex-web), despues de cada build:

    python3 -I apply_seo.py /ruta/al/sitio

Toca solo: <title>, meta description, Open Graph/Twitter, JSON-LD, alt de
imagenes, un bloque "Sobre la tela" con preguntas en cada ficha, las paginas
/usos/*.html, enlaces a esas paginas (mosaicos de inicio y pie), sitemap.xml
y noindex en 404. Todo lo que inserta va entre <!--seo:...--> para poder
volver a correrlo sin duplicar nada.
"""
import html, json, os, re, sys, datetime, glob

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
SITE = 'https://textilesbeitex.mx'
BRAND = 'Textiles Beitex'
WA = '55 5351 3925'
ML = 'https://www.mercadolibre.com.mx/pagina/textilesbeitex'
GMAP = 'https://www.google.com/maps/place/?q=place_id:ChIJq5xrLDX50YURd9XMZYa7Abw'
TODAY = datetime.date.today().isoformat()
e = lambda s: html.escape(s, quote=True)


def rd(p):
    return open(os.path.join(ROOT, p), encoding='utf-8').read()


def wr(p, s):
    full = os.path.join(ROOT, p)
    os.makedirs(os.path.dirname(full) or '.', exist_ok=True)
    open(full, 'w', encoding='utf-8').write(s)


def strip_tags(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


def fit(s, n):
    """Recorta a n caracteres sin cortar palabras."""
    if len(s) <= n:
        return s
    s = s[:n - 1].rsplit(' ', 1)[0].rstrip(',;:')
    return s + '…'


# ---------------------------------------------------------------- usos
USOS = [
    dict(tag='escolar', desc='Telas por kilo para uniformes escolares: Sportock, Micropiqué, Piqué 50/50, Interlock, Felpa y Premiere. Desde 1 kg, con factura y envío a todo México.', slug='telas-para-uniformes-escolares', h1='Telas para uniformes escolares',
         title='Telas para uniformes escolares en CDMX | Textiles Beitex', short='Uniformes escolares',
         alt='Uniformes escolares hechos con tela por kilo',
         intro='Telas de punto por kilo para pants, conjuntos deportivos, playeras tipo polo y chamarras escolares. '
               'Las vendemos desde 1 kg, con precio especial por rollo para uniformeras, talleres y escuelas.'),
    dict(tag='medico', desc='Tela Jurly / Fourway para uniformes médicos y scrubs: poliéster con spandex que estira en todas direcciones. Por metro desde 1 m, con factura y envío.', slug='tela-para-uniformes-medicos', h1='Tela para uniformes médicos y scrubs',
         title='Tela para uniformes médicos y scrubs | Textiles Beitex', short='Uniformes médicos',
         alt='Uniforme médico tipo scrub',
         intro='La tela Jurly / Fourway es poliéster con spandex: estira en todas direcciones y es la que más nos piden '
               'para uniformes quirúrgicos y scrubs. Se vende por metro desde 1 m, en muchos colores.'),
    dict(tag='deportivo', desc='Telas deportivas por kilo y metro: Sportock, Micropiqué, Piqué Vera, Dublín, Saludable y Brush DTY. Para uniformes de equipo y ropa fitness.', slug='telas-deportivas', h1='Telas deportivas para uniformes y ropa fitness',
         title='Telas deportivas para uniformes y fitness | Textiles Beitex', short='Deportivo y fitness',
         alt='Ropa deportiva hecha con tela de poliéster',
         intro='Telas de poliéster y poliéster con spandex para playeras deportivas, uniformes de equipo, conjuntos '
               'deportivos y ropa fitness. Por kilo o por metro, con factura y envío a todo México.'),
    dict(tag='invierno', desc='Telas para sudaderas, pants y chamarras: Felpa Nacional, Felpa China, Felpa Spun, Sportock y Diablo / Ángeles. Desde 1 kg o 1 m, con envío.', slug='telas-para-sudaderas-y-chamarras', h1='Telas para sudaderas, pants y chamarras',
         title='Telas para sudaderas, pants y chamarras | Textiles Beitex', short='Ropa de invierno',
         alt='Sudadera hecha con tela de felpa',
         intro='Felpas y telas gruesas para sudaderas, pants, chamarras y ropa de invierno. La felpa se vende por kilo '
               'y la tela Diablo / Ángeles por metro.'),
    dict(tag='sublimacion', desc='Telas 100% poliéster para sublimar: Bombay, Micropiqué, Sportock, Dublín, felpas, Forro Millenium y más. Desde 1 kg o 1 m, con envío a todo México.', slug='telas-para-sublimar', h1='Telas para sublimar',
         title='Telas para sublimar, 100% poliéster | Textiles Beitex', short='Sublimación',
         alt='Prenda sublimada a todo color',
         intro='Para sublimar se necesita tela de poliéster: entre más poliéster, más vivo queda el color. '
               'Estas telas sirven para sublimación y se venden desde 1 kg o 1 m.'),
    dict(tag='forro', desc='Telas ligeras por metro para forro de chamarras y sacos y para playeras promocionales: Forro Millenium y Bombay. Desde 1 m, con factura y envío.', slug='telas-para-forro', h1='Telas para forro y telas ligeras',
         title='Telas para forro y telas ligeras por metro | Textiles Beitex', short='Forros y telas ligeras',
         alt='Forro de tela ligera',
         intro='Telas ligeras por metro para forrar chamarras y sacos, y para playeras de campaña o promocionales.'),
]
USO_BY_TAG = {u['tag']: u for u in USOS}
USO_BY_LABEL = {}

# ---------------------------------------------------------------- datos de telas (leidos del propio sitio)
cat = rd('catalogo.html')
CARDS = {}
for m in re.finditer(r'<article class="card"[^>]*data-name="([^"]*)"[^>]*data-tags="([^"]*)"[^>]*>.*?</article>', cat, re.S):
    href = re.search(r'href="telas/([^"]+)\.html"', m.group(0)).group(1)
    CARDS[href] = dict(card=m.group(0), name=html.unescape(m.group(1)), tags=m.group(2).split())

TELAS = {}
for p in sorted(glob.glob(os.path.join(ROOT, 'telas', '*.html'))):
    slug = os.path.basename(p)[:-5]
    s = open(p, encoding='utf-8').read()
    if 'class="prod"' not in s:
        continue
    h1 = strip_tags(re.search(r'<h1>(.*?)</h1>', s).group(1))
    name = re.sub(r'^Tela\s+', '', h1)
    lead = strip_tags(re.search(r'</h1><p>(.*?)</p>', s).group(1)).rstrip('.')
    price = re.search(r'<span class="price">\$([\d.,]+)<small> por (kg|metro)</small>', s)
    minimo = strip_tags(re.search(r'Compra mínima</span><br><b>(.*?)</b>', s).group(1))
    specs = dict((strip_tags(a), strip_tags(b)) for a, b in re.findall(r'<tr><td>(.*?)</td><td>(.*?)</td></tr>', s))
    colors = [html.unescape(c) for c in re.findall(r'data-col="([^"]+)"', s)]
    eyebrow = re.search(r'<div class="eyebrow"[^>]*>(.*?)</div>', s)
    uses = [strip_tags(x) for x in eyebrow.group(1).split('·')] if eyebrow else []
    img = re.search(r'<div class="big"><img[^>]*src="\.\./(img/[^"]+)"', s).group(1)
    TELAS[slug] = dict(slug=slug, name=name, lead=lead, price=price.group(1), unit=price.group(2), min=minimo,
                       specs=specs, colors=colors, uses=uses, img=img,
                       tags=CARDS.get(slug, {}).get('tags', []))

LABEL2TAG = {}
# relacion etiqueta visible -> uso, sacada de los chips del catalogo
for tag, lab in re.findall(r'<button class="chip" data-f="([a-z]+)">([^<]+)<span>', cat):
    LABEL2TAG[html.unescape(lab).strip()] = tag

# ---------------------------------------------------------------- geo y horario (del sitio)
contacto = rd('contacto.html')
g = re.search(r'maps\?q=(-?[\d.]+),(-?[\d.]+)', contacto)
LAT, LNG = (float(g.group(1)), float(g.group(2))) if g else (19.434284, -99.1267522)

STORE = {
    "@context": "https://schema.org",
    "@type": "Store",
    "@id": SITE + "/#tienda",
    "name": BRAND,
    "description": "Venta de telas por kilo, metro y rollo al mayoreo y menudeo en el Centro Histórico de la CDMX. Facturamos y enviamos a todo México.",
    "url": SITE + "/",
    "image": SITE + "/img/site/local.jpg",
    "telephone": "+52 55 5351 3925",
    "email": "ventas@textilesbeitex.mx",
    "priceRange": "$",
    "currenciesAccepted": "MXN",
    "address": {"@type": "PostalAddress", "streetAddress": "Margil 6 Local 1, Centro Histórico",
                "addressLocality": "Ciudad de México", "addressRegion": "CDMX", "postalCode": "06060",
                "addressCountry": "MX"},
    "geo": {"@type": "GeoCoordinates", "latitude": LAT, "longitude": LNG},
    "hasMap": GMAP,
    "areaServed": {"@type": "Country", "name": "México"},
    "sameAs": [ML],
    "openingHoursSpecification": [
        {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
         "opens": "09:30", "closes": "18:00"},
        {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "09:30", "closes": "15:00"}],
}
WEBSITE = {"@context": "https://schema.org", "@type": "WebSite", "@id": SITE + "/#web", "name": BRAND,
           "alternateName": "Beitex", "url": SITE + "/", "inLanguage": "es-MX", "publisher": {"@id": SITE + "/#tienda"}}
SELLER = {"@type": "Organization", "@id": SITE + "/#tienda", "name": BRAND}


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + '</script>'


def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u}
                                for i, (n, u) in enumerate(items)]}


def faq_ld(qas):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in qas]}


def faq_html(qas, title='Preguntas frecuentes'):
    out = [f'<h2>{e(title)}</h2>']
    for i, (q, a) in enumerate(qas):
        out.append(f'<details{" open" if i == 0 else ""}><summary>{e(q)}</summary><p>{a}</p></details>')
    return ''.join(out)


# ---------------------------------------------------------------- cabecera
def set_head(s, path, title, desc, og_type='website', image=None, img_wh=None, lds=(), robots=None):
    url = SITE + '/' + ('' if path == 'index.html' else path)
    image = image or SITE + '/img/site/local.jpg'
    s = re.sub(r'<title>.*?</title>', '<title>' + e(title) + '</title>', s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + e(desc) + '">', s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="' + url + '">', s, count=1)
    # quitar metas sociales previos (del build o de una corrida anterior)
    s = re.sub(r'<meta property="og:[^"]*" content="[^"]*">', '', s)
    s = re.sub(r'<!--seo:head-->.*?<!--/seo:head-->\n?', '', s, flags=re.S)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', s, flags=re.S)
    s = re.sub(r'\n(?=\n<link rel="icon")', '', s)
    meta = [
        f'<meta name="robots" content="{robots or "index, follow, max-image-preview:large"}">',
        f'<meta property="og:type" content="{og_type}">',
        f'<meta property="og:site_name" content="{BRAND}">',
        '<meta property="og:locale" content="es_MX">',
        f'<meta property="og:title" content="{e(title)}">',
        f'<meta property="og:description" content="{e(desc)}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{image}">',
    ]
    if img_wh:
        meta += [f'<meta property="og:image:width" content="{img_wh[0]}">', f'<meta property="og:image:height" content="{img_wh[1]}">']
    meta += ['<meta name="twitter:card" content="summary_large_image">',
             f'<meta name="twitter:title" content="{e(title)}">',
             f'<meta name="twitter:description" content="{e(desc)}">',
             f'<meta name="twitter:image" content="{image}">']
    block = '<!--seo:head-->' + ''.join(meta) + ''.join(ld(x) for x in lds) + '<!--/seo:head-->\n'
    s = s.replace('<link rel="icon"', block + '<link rel="icon"', 1)
    # lineas vacias que deja el build despues del canonical
    s = re.sub(r'(<link rel="canonical"[^>]*>)\n+', r'\1\n', s)
    return s


def put_block(s, key, content, before):
    """Inserta (o reemplaza) un bloque marcado antes de 'before'."""
    s = re.sub(r'<!--seo:' + key + r'-->.*?<!--/seo:' + key + r'-->', '', s, flags=re.S)
    if not content:
        return s
    return s.replace(before, '<!--seo:' + key + '-->' + content + '<!--/seo:' + key + '-->' + before, 1)


def footer_links(s, r):
    links = ' · '.join(f'<a href="{r}usos/{u["slug"]}.html">{e(u["h1"])}</a>' for u in USOS)
    content = f'<p class="seolinks"><b>Telas por uso:</b> {links}</p>'
    return put_block(s, 'foot', content, '<div class="legal">')


def fix_alts(s):
    # mosaicos de usos en inicio
    for u in USOS:
        s = re.sub(r'(<img src="(?:\.\./)?img/usos/' + {'escolar': 'escolar', 'medico': 'medico', 'deportivo': 'deportivo',
                   'invierno': 'invierno', 'sublimacion': 'sublimacion', 'forro': 'forro'}[u['tag']] + r'\.jpg" alt=")[^"]*"',
                   r'\g<1>' + e(u['alt']) + '"', s)
    return s


def uso_tiles_links(s, r=''):
    for u in USOS:
        s = s.replace(f'href="{r}catalogo.html#{u["tag"]}"', f'href="{r}usos/{u["slug"]}.html"')
    return s


# ---------------------------------------------------------------- textos por tela
def unit_word(t):
    return 'kilo' if t['unit'] == 'kg' else 'metro'


def tela_title(t):
    base = f'Tela {t["name"]} por {unit_word(t)}'
    for cand in (f'{base} en CDMX | {BRAND}', f'{base} | {BRAND}'):
        if len(cand) <= 60:
            return cand
    return f'{base} | {BRAND}'


def tela_desc(t):
    sp = t['specs']
    n = len(t['colors'])
    comp = sp.get('Composición', '').lower()
    lead = t['lead'][0].lower() + t['lead'][1:]
    base = (f'Tela {t["name"]} {comp}'.strip() + f'. ${t["price"]} por {t["unit"]}, desde {t["min"]}'
            + (f', {n} colores' if n > 1 else '') + f'. Para {lead}.')
    for tail in (' Facturamos y enviamos a todo México.', ' Envíos a todo México.', ''):
        if len(base + tail) <= 158:
            return base + tail
    return fit(base, 158)


def tela_qas(t):
    sp = t['specs']
    qas = [(f'¿Cuál es la compra mínima de tela {t["name"]}?',
            f'Puedes comprar desde {e(t["min"])}. Se vende por {unit_word(t)} y también por rollo completo'
            + (f' ({e(sp["Rollo"])})' if sp.get('Rollo') else '') + '.')]
    if t['unit'] == 'kg' and sp.get('Rendimiento'):
        qas.append((f'¿Cuántos metros rinde un kilo de {t["name"]}?',
                    f'Rinde aproximadamente {e(sp["Rendimiento"])}'
                    + (f', con {e(sp["Ancho"])} de ancho' if sp.get('Ancho') else '') + '.'))
    qas.append((f'¿Cuánto cuesta el rollo de {t["name"]}?',
                f'El rollo tiene precio especial de mayoreo. Te lo cotizamos por WhatsApp al '
                f'<a href="https://wa.me/525553513925" data-wa="Hola, quiero cotizar rollos de tela {e(t["name"])}">{WA}</a>.'))
    if len(t['colors']) > 1:
        qas.append((f'¿En qué colores hay tela {t["name"]}?',
                    f'Tenemos {len(t["colors"])} colores: {e(", ".join(t["colors"]))}. Los tonos en pantalla son aproximados.'))
    qas.append(('¿Facturan y hacen envíos?',
                'Sí, facturamos y enviamos a toda la república. También puedes recogerla en nuestro local de Margil #6, '
                'Centro Histórico de la CDMX.'))
    return qas


def tela_about(t):
    sp = t['specs']
    usos = []
    for lab in t['uses']:
        tag = LABEL2TAG.get(lab)
        if tag in USO_BY_TAG:
            u = USO_BY_TAG[tag]
            usos.append(f'<a href="../usos/{u["slug"]}.html">{e(lab.lower())}</a>')
    bits = []
    if sp.get('Composición'):
        bits.append(f'es {e(sp["Composición"].lower())}')
    if sp.get('Gramaje'):
        bits.append(f'pesa {e(sp["Gramaje"])}')
    if sp.get('Ancho'):
        bits.append(f'mide {e(sp["Ancho"])} de ancho')
    p1 = f'La tela {e(t["name"])} ' + (', '.join(bits[:-1]) + ' y ' + bits[-1] if len(bits) > 1 else ''.join(bits)) + '. '
    p1 += f'Se usa sobre todo para {e(t["lead"][0].lower() + t["lead"][1:])}. '
    p1 += (f'La vendemos por {unit_word(t)} desde {e(t["min"])}, y por rollo completo con precio de mayoreo.')
    p2 = ''
    if usos:
        p2 = '<p>Ver más telas para ' + (', '.join(usos[:-1]) + ' y ' + usos[-1] if len(usos) > 1 else usos[0]) + '.</p>'
    qas = tela_qas(t)
    content = (f'<section class="band"><div class="wrap two"><div><h2>Sobre la tela {e(t["name"])}</h2><p>{p1}</p>{p2}'
               f'<p>Visítanos en el Centro Histórico de la CDMX para verla y tocarla, o cotízala desde aquí y te la enviamos.</p></div>'
               f'<div>{faq_html(qas)}</div></div></section>')
    return content, qas


def tela_product_ld(t, desc):
    url = f'{SITE}/telas/{t["slug"]}.html'
    unit_code = 'KGM' if t['unit'] == 'kg' else 'MTR'
    prod = {
        "@context": "https://schema.org", "@type": "Product",
        "name": f'Tela {t["name"]}', "description": desc, "sku": t['slug'],
        "image": f'{SITE}/{t["img"]}', "url": url, "category": "Telas",
        "offers": {
            "@type": "Offer", "url": url, "priceCurrency": "MXN", "price": t['price'].replace(',', ''),
            "priceSpecification": {"@type": "UnitPriceSpecification", "price": t['price'].replace(',', ''),
                                   "priceCurrency": "MXN", "unitCode": unit_code,
                                   "referenceQuantity": {"@type": "QuantitativeValue", "value": 1, "unitCode": unit_code}},
            "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/NewCondition",
            "seller": SELLER,
            "hasMerchantReturnPolicy": {"@type": "MerchantReturnPolicy", "applicableCountry": "MX",
                                        "returnPolicyCategory": "https://schema.org/MerchantReturnNotPermitted"},
        },
    }
    if t['specs'].get('Composición'):
        prod['material'] = t['specs']['Composición']
    if t['colors']:
        prod['color'] = ', '.join(t['colors'])
    return prod


# ---------------------------------------------------------------- paginas de uso (nuevas)
def make_uso_page(u, shell):
    slugs = [k for k, v in TELAS.items() if u['tag'] in v['tags']]
    slugs.sort(key=lambda k: TELAS[k]['name'].lower())
    cards = ''.join(CARDS[k]['card'] for k in slugs if k in CARDS)
    cards = cards.replace('href="telas/', 'href="../telas/').replace('src="img/', 'src="../img/')
    rows = ''.join(
        f'<tr><td><a href="../telas/{k}.html">{e(TELAS[k]["name"])}</a></td><td>{e(TELAS[k]["specs"].get("Composición", ""))}</td>'
        f'<td>{e(TELAS[k]["specs"].get("Gramaje", ""))}</td><td>{e(TELAS[k]["specs"].get("Ancho", ""))}</td>'
        f'<td>Por {unit_word(TELAS[k])}</td></tr>' for k in slugs)
    names = [TELAS[k]['name'] for k in slugs]
    listed = ', '.join(names[:-1]) + ' y ' + names[-1] if len(names) > 1 else names[0]
    qas = [
        (f'¿Qué tela me conviene para {u["short"].lower()}?',
         f'Las que más nos piden para esto son {e(listed)}. Abre cada ficha para ver gramaje, ancho y colores, '
         f'o escríbenos por WhatsApp al <a href="https://wa.me/525553513925" data-wa="Hola, busco tela para {e(u["short"].lower())}">{WA}</a> y te recomendamos una.'),
        ('¿Cuál es la compra mínima?', 'Desde 1 kilo o 1 metro, según la tela. El rollo completo tiene precio especial de mayoreo y se cotiza por WhatsApp.'),
        ('¿Facturan y hacen envíos?', 'Sí. Facturamos y enviamos a toda la república, de 1 a 5 días hábiles. También puedes recoger en el local.'),
        ('¿Dónde está su tienda?', 'En Margil #6 Local 1, esquina con República de Guatemala, Centro Histórico de la CDMX. '
                                   'Abrimos de lunes a viernes de 9:30 a 18:00 y sábados de 9:30 a 15:00.'),
    ]
    others = ' · '.join(f'<a href="{o["slug"]}.html">{e(o["h1"])}</a>' for o in USOS if o is not u)
    main = (f'<div class="pagehead"><div class="wrap"><div class="crumb"><a href="../index.html">Inicio</a> › '
            f'<a href="../catalogo.html">Catálogo</a> › {e(u["short"])}</div><h1 style="margin-top:14px">{e(u["h1"])}</h1>'
            f'<p>{e(u["intro"])}</p></div></div>'
            f'<section class="band" style="padding-top:28px"><div class="wrap"><div class="grid">{cards}</div></div></section>'
            f'<section class="band soft"><div class="wrap"><div class="head"><h2>Compara las telas</h2></div>'
            f'<div style="overflow-x:auto"><table class="specs"><thead><tr><td><b>Tela</b></td><td><b>Composición</b></td>'
            f'<td><b>Gramaje</b></td><td><b>Ancho</b></td><td><b>Se vende</b></td></tr></thead><tbody>{rows}</tbody></table></div></div></section>'
            f'<section class="band"><div class="wrap two"><div>{faq_html(qas)}</div>'
            f'<div><h2>Cotiza tu tela</h2><p>Manda por WhatsApp la tela, el color y la cantidad, y te contestamos con el precio. '
            f'Si compras rollo completo, te damos precio de mayoreo.</p>'
            f'<a class="btn wa" href="https://wa.me/525553513925" data-wa="Hola, busco tela para {e(u["short"].lower())}">Cotizar por WhatsApp</a>'
            f'<p class="note" style="margin-top:18px">Otras telas por uso: {others}</p></div></div></section>')
    s = re.sub(r'<main>.*</main>', lambda m: '<main>\n' + main + '\n</main>', shell, count=1, flags=re.S)
    # rutas relativas un nivel abajo
    s = re.sub(r'(href|src|action)="(?!https?:|mailto:|tel:|#|/|\.\./|data:)([^"]*)"', r'\1="../\2"', s)
    path = f'usos/{u["slug"]}.html'
    desc = u['desc']
    item_list = {"@context": "https://schema.org", "@type": "ItemList", "name": u['h1'],
                 "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f'{SITE}/telas/{k}.html',
                                      "name": f'Tela {TELAS[k]["name"]}'} for i, k in enumerate(slugs)]}
    image = f'{SITE}/img/usos/{u["tag"]}.jpg' if os.path.exists(os.path.join(ROOT, 'img', 'usos', u['tag'] + '.jpg')) else None
    s = set_head(s, path, u['title'], desc, image=image,
                 lds=[crumbs([('Inicio', '/'), ('Catálogo', '/catalogo.html'), (u['short'], '/' + path)]), item_list, faq_ld(qas)])
    s = footer_links(s, '../')
    wr(path, s)
    return path


# ---------------------------------------------------------------- paginas existentes
PAGES = {
    'index.html': ('Telas por kilo y metro al mayoreo en CDMX | Textiles Beitex',
                   'Telas por kilo, metro y rollo en el Centro de la CDMX: Sportock, Jurly / Fourway, felpas, '
                   'micropiqué y más. Desde 1 kg o 1 m, con factura y envío a todo México.'),
    'catalogo.html': ('Catálogo de telas por kilo y metro | Textiles Beitex CDMX', None),
    'como-comprar.html': ('Cómo comprar telas al mayoreo y menudeo | Textiles Beitex', None),
    'contacto.html': ('Tienda de telas en el Centro CDMX: contacto | Textiles Beitex',
                      'Margil #6 Local 1, esquina República de Guatemala, Centro Histórico CDMX. WhatsApp '
                      '55 5351 3925. Lunes a viernes 9:30 a 18:00, sábado 9:30 a 15:00.'),
    'blog.html': ('Blog textil: guías para elegir y trabajar telas | Textiles Beitex', None),
    'privacidad.html': (None, None),
    'no-cambios.html': (None, None),
}

BLOG_TITLES = {
    'blog/tenido-de-textiles.html': 'Teñido de textiles: cómo funciona el proceso | Textiles Beitex',
    'blog/fabricacion-sobre-pedido.html': 'Fabricación de telas sobre pedido en CDMX | Textiles Beitex',
    'blog/capitonados.html': 'Capitonados a tu medida: guía completa | Textiles Beitex',
}


def current(s, tag):
    if tag == 'title':
        return html.unescape(re.search(r'<title>(.*?)</title>', s, re.S).group(1))
    return html.unescape(re.search(r'<meta name="description" content="([^"]*)"', s).group(1))


def main():
    shell = rd('catalogo.html')
    done = []
    # inicio y paginas generales
    for path, (title, desc) in PAGES.items():
        if not os.path.exists(os.path.join(ROOT, path)):
            continue
        s = rd(path)
        title = title or current(s, 'title')
        desc = desc or current(s, 'desc')
        lds = []
        if path == 'index.html':
            lds = [STORE, WEBSITE]
            s = uso_tiles_links(s)
            s = fix_alts(s)
            s = s.replace('<h1>Telas por kilo y por metro, directo de fábrica', '<h1>Telas por kilo y por metro en CDMX, directo de fábrica')
        elif path == 'contacto.html':
            lds = [STORE, crumbs([('Inicio', '/'), ('Contacto', '/contacto.html')])]
        else:
            name = strip_tags(re.search(r'<h1[^>]*>(.*?)</h1>', s).group(1))
            lds = [crumbs([('Inicio', '/'), (name, '/' + path)])]
        if path == 'catalogo.html':
            links = ''.join(f'<a class="chip" href="usos/{u["slug"]}.html">{e(u["short"])}</a>' for u in USOS)
            s = put_block(s, 'catusos', f'<h3>Guías por uso</h3><div class="seochips">{links}</div>', '<h3>Se vende por</h3>')
        s = set_head(s, path, title, desc, lds=lds)
        s = footer_links(s, '')
        wr(path, s)
        done.append(path)

    # 404
    if os.path.exists(os.path.join(ROOT, '404.html')):
        s = rd('404.html')
        s = set_head(s, '404.html', current(s, 'title'), current(s, 'desc'), robots='noindex, follow')
        s = re.sub(r'<link rel="canonical" href="[^"]*">\n?', '', s)
        wr('404.html', s)

    # fichas
    for slug, t in TELAS.items():
        path = f'telas/{slug}.html'
        s = rd(path)
        desc = tela_desc(t)
        about, qas = tela_about(t)
        s = put_block(s, 'about', about, '<section class="band soft"><div class="wrap"><div class="head"><h2>Telas parecidas</h2>')
        s = s.replace(f'<div class="big"><img class="sw" src="../{t["img"]}" alt="Tela {t["name"]}"',
                      f'<div class="big"><img class="sw" src="../{t["img"]}" alt="{e("Tela " + t["name"] + " " + t["specs"].get("Composición", "").lower()).strip()}"')
        s = re.sub(r'(<div class="big"><img class="sw" [^>]*?)(?: fetchpriority="high")?( width=)', r'\1 fetchpriority="high"\2', s, count=1)
        s = set_head(s, path, tela_title(t), desc, og_type='product', image=f'{SITE}/{t["img"]}', img_wh=(600, 600),
                     lds=[tela_product_ld(t, desc), crumbs([('Inicio', '/'), ('Catálogo', '/catalogo.html'), (t['name'], '/' + path)]), faq_ld(qas)])
        s = footer_links(s, '../')
        wr(path, s)
        done.append(path)

    # blog
    for p in sorted(glob.glob(os.path.join(ROOT, 'blog', '*.html'))):
        path = 'blog/' + os.path.basename(p)
        s = rd(path)
        h1 = strip_tags(re.search(r'<h1[^>]*>(.*?)</h1>', s).group(1))
        cover = re.search(r'<img class="cover" src="\.\./([^"]+)"', s)
        image = f'{SITE}/{cover.group(1)}' if cover else None
        if cover:
            s = re.sub(r'(<img class="cover" src="[^"]+") alt="[^"]*"', r'\1 alt="' + e(h1) + '"', s, count=1)
        desc = current(s, 'desc')
        post = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": h1, "description": desc,
                "url": f'{SITE}/{path}', "inLanguage": "es-MX", "author": SELLER, "publisher": SELLER,
                "mainEntityOfPage": f'{SITE}/{path}'}
        if image:
            post['image'] = image
        s = set_head(s, path, BLOG_TITLES.get(path) or current(s, 'title'), desc, og_type='article', image=image,
                     lds=[post, crumbs([('Inicio', '/'), ('Blog', '/blog.html'), (h1, '/' + path)])])
        s = footer_links(s, '../')
        wr(path, s)
        done.append(path)

    # usos
    for u in USOS:
        done.append(make_uso_page(u, shell))

    # css minimo para los bloques nuevos (una sola vez)
    css_p = os.path.join(ROOT, 'assets', 'site.css')
    css = open(css_p, encoding='utf-8').read()
    css = re.sub(r'/\*seo\*/.*?/\*/seo\*/\n?', '', css, flags=re.S)
    css += ('/*seo*/.seolinks{font-size:14px;line-height:1.9;margin:22px 0 0;padding-top:18px;border-top:1px solid rgba(255,255,255,.15)}'
            '.seolinks a{display:inline!important;margin:0!important}'
            '.seochips{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 18px}.seochips .chip{text-decoration:none}/*/seo*/\n')
    open(css_p, 'w', encoding='utf-8').write(css)

    # sitemap
    urls = []
    for path in sorted(set(done), key=lambda x: (x != 'index.html', x.count('/'), x)):
        if path == '404.html':
            continue
        loc = SITE + '/' + ('' if path == 'index.html' else path)
        extra = ''
        if path.startswith('telas/') and path[6:-5] in TELAS:
            t = TELAS[path[6:-5]]
            extra = f'<image:image><image:loc>{SITE}/{t["img"]}</image:loc></image:image>'
        urls.append(f'  <url><loc>{loc}</loc><lastmod>{TODAY}</lastmod>{extra}</url>')
    wr('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
       'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + '\n'.join(urls) + '\n</urlset>\n')
    wr('robots.txt', 'User-agent: *\nAllow: /\n\nSitemap: https://textilesbeitex.mx/sitemap.xml\n')
    print('SEO aplicado a', len(done), 'páginas;', len(TELAS), 'telas;', len(USOS), 'páginas de uso')


if __name__ == '__main__':
    main()
