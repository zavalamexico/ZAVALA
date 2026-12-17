#!/usr/bin/env python3
"""
Genera el sitio estático de ZAVALA a partir de _fuente/piezas.json.

Uso (desde la carpeta raíz del sitio):
    python3 _fuente/build.py

Para agregar o editar una pieza: edita _fuente/piezas.json y vuelve a correr
este script. Las imágenes ya optimizadas viven en assets/img/piezas/ y su lista
(con medidas) en _fuente/imagenes.json.
"""
import json, html, os, re
from urllib.parse import quote, urlparse
from datetime import date

# ---------------------------------------------------------------------------
# CONFIGURACIÓN: cambia SITE_URL por la dirección final del sitio.
#   GitHub Pages sin dominio propio:  https://TU-USUARIO.github.io/NOMBRE-DEL-REPO
#   Con dominio propio:               https://www.zavala.mx  (ejemplo)
# ---------------------------------------------------------------------------
SITE_URL = os.environ.get("SITE_URL", "https://zavalamexico.github.io/ZAVALA").rstrip("/")
BASE_PATH = (urlparse(SITE_URL).path.rstrip("/") + "/") or "/"

# Formulario de novedades del pie de página (nombre y correo). Pega aquí la URL de la
# "aplicación web" de Google Apps Script que guarda los contactos en tu hoja de Google
# Sheets (ver _fuente/formulario-google-sheets.md). Vacío = el formulario no se muestra.
# Estadísticas anónimas de visitas (Umami Cloud, sin cookies). Vacío = sin estadísticas.
UMAMI_ID = os.environ.get("UMAMI_ID", "9cd51d59-07d0-4a99-a039-8e843806f200").strip()
FORM_URL = os.environ.get("FORM_URL", "https://script.google.com/macros/s/AKfycbwFi_BEhsAKt86odykvEt5GuMGCnXfXK5ai7oXYndTAdMMlBIz8RtVuDdm64m8SuMkG/exec").strip()

MARCA = "ZAVALA"
WHATSAPP = "524495253010"          # 449 525 3010, con lada de México (52)
TELEFONO_VISIBLE = "449 525 3010"
CORREO = "zavalaa.mexico@gmail.com"
INSTAGRAM = "zavala.mexico"
DIRECCION = "Calle Juan de Montoro #447, Aguascalientes, Ags., 20000"
MAPA = "https://www.google.com/maps/search/?api=1&query=" + quote("Calle Juan de Montoro 447, Aguascalientes, Ags. 20000")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, "_fuente")
PIEZAS = json.load(open(os.path.join(F, "piezas.json"), encoding="utf-8"))
IMGS = json.load(open(os.path.join(F, "imagenes.json"), encoding="utf-8"))

e = html.escape


def svg(name, cls="", label=None):
    s = open(os.path.join(ROOT, "assets/img/marca", name + ".svg"), encoding="utf-8").read()
    attrs = f' class="{cls}"' if cls else ""
    attrs += f' role="img" aria-label="{e(label)}"' if label else ' aria-hidden="true" focusable="false"'
    return s.replace("<svg ", f"<svg{attrs} ", 1)


# --- color -----------------------------------------------------------------
def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _hex(c):
    return "#" + "".join(f"{max(0, min(255, round(v))):02x}" for v in c)


def mix(a, b, t):
    """Mezcla el color a con b en proporción t (0 = a, 1 = b)."""
    return _hex(tuple(x * (1 - t) + y * t for x, y in zip(_rgb(a), _rgb(b))))


def lum(hexc):
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (v / 255 for v in _rgb(hexc))
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contraste(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def on(hexc):
    """Color de texto legible sobre un fondo (WCAG)."""
    return "#1e1e1e" if lum(hexc) > 0.22 else "#f4f1ec"


PAPEL = "#f4f0ea"


def colores(p):
    """Deriva los colores de la página de una pieza a partir de su paleta.
    t  = color del título gigante (el más intenso de la paleta, con contraste suficiente)
    k  = tono profundo del mismo color, para textos y el pie de página
    bg = papel apenas teñido, tint = fondo de su tarjeta, tl = color claro sobre k"""
    croma = lambda h: max(_rgb(h)) - min(_rgb(h))
    t = p.get("acento") or max(p["paleta"], key=croma)
    while contraste(t, PAPEL) < 3.6:
        t = mix(t, "#000000", .07)
    bg = mix(PAPEL, t, .045)
    k = t
    while contraste(k, bg) < 10:
        k = mix(k, "#000000", .1)
    tl = mix(t, "#ffffff", .25)
    while contraste(tl, k) < 5:
        tl = mix(tl, "#ffffff", .1)
    return {"t": t, "k": k, "bg": bg, "tint": mix(PAPEL, t, .14), "tl": tl}


def css_vars(c):
    return ";".join(f"--{n}:{v}" for n, v in c.items())


def wa(texto):
    return f"https://wa.me/{WHATSAPP}?text=" + quote(texto)


def img(key, pre, alt, sizes, cls="", eager=False, extra=""):
    v = IMGS[key]
    big = v[-1]
    srcset = ", ".join(f"{pre}{x['src']} {x['w']}w" for x in v)
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    return (f'<img{c} src="{pre}{big["src"]}" srcset="{srcset}" sizes="{sizes}" '
            f'width="{big["w"]}" height="{big["h"]}" alt="{e(alt)}" {load}{extra}>')


def dots(paleta, cls="dots"):
    return f'<span class="{cls}" aria-hidden="true">' + "".join(
        f'<i style="--c:{c}"></i>' for c in paleta) + "</span>"


def roll(texto):
    """Texto que 'rueda' letra por letra al pasar el cursor (como en la referencia)."""
    chars = lambda: "".join(f'<span style="--i:{i}">{e(ch) if ch != " " else "&nbsp;"}</span>' for i, ch in enumerate(texto))
    return f'<span class="roll" aria-hidden="true"><span class="roll__a">{chars()}</span><span class="roll__b">{chars()}</span></span>'


ICON_WA = '<svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.8-1.2.2-.6.2-1.1.1-1.2l-.5-.3Z"/></svg>'
ARROW = '<svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18"><path fill="none" stroke="currentColor" stroke-width="2" d="M4 12h15m-6-6 6 6-6 6"/></svg>'

HOME_COLORS = {"t": "#1e1e1e", "k": "#1e1e1e", "bg": "#f2f0ec", "tint": "#e8e4dd", "tl": "#c8c0b0"}


# ---------------------------------------------------------------------------
# Plantilla general
# ---------------------------------------------------------------------------
def layout(*, pre, path, title, desc, body, og_img="assets/og/zavala.jpg", body_cls="", colors=None, jsonld=None, extra_end=""):
    url = SITE_URL + "/" + path
    c = colors or HOME_COLORS
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    return f"""<!doctype html>
<html lang="es-MX">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(url)}">
<meta name="theme-color" content="{c['bg']}">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_MX">
<meta property="og:site_name" content="{MARCA}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{SITE_URL}/{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{pre}favicon.ico" sizes="32x32">
<link rel="icon" href="{pre}assets/icons/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{pre}assets/icons/apple-touch-icon.png">
<link rel="manifest" href="{pre}site.webmanifest">
<link rel="preload" href="{pre}assets/fonts/unbounded-latin-900-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{pre}assets/fonts/open-sauce-one-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{pre}assets/css/zavala.css?v={ver('assets/css/zavala.css')}">{umami()}
<script>document.documentElement.classList.add("js");addEventListener("pagereveal",function(e){{if(e.viewTransition)document.documentElement.classList.add("vt")}})</script>
{ld}
</head>
<body class="{body_cls}" style="{css_vars(c)}">
<a class="skip" href="#contenido">Saltar al contenido</a>
{header(pre)}
<main id="contenido">
{body}
</main>
{footer(pre)}
{extra_end}
<script src="{pre}assets/js/vendor/lenis.min.js?v={ver('assets/js/vendor/lenis.min.js')}" defer></script>
<script src="{pre}assets/js/zavala.js?v={ver('assets/js/zavala.js')}" defer></script>
</body>
</html>
"""


NAV = [("Inicio", ""), ("Colección", "#coleccion"), ("Historia", "#historia"), ("Manifiesto", "#por-que-no"), ("Contacto", "#contacto")]


def header(pre):
    home = pre or "./"
    piezas = "".join(f'<li><a href="{pre}piezas/{p["slug"]}/"><i style="--c:{colores(p)["t"]}"></i>{e(p["nombre"])}</a></li>' for p in PIEZAS)
    nav = "".join(f'<li style="--n:{i}"><a href="{pre + h if h else home}" aria-label="{n}" data-menu-link>{roll(n)}</a></li>' for i, (n, h) in enumerate(NAV))
    return f"""<header class="hdr" data-hdr>
  <a class="hdr__pill hdr__coll" href="{pre}#coleccion">{roll('Colección')}<span class="sr">Colección</span></a>
  <a class="hdr__brand" href="{home}" aria-label="{MARCA}, inicio">{svg('ojo', 'hdr__eye')}<span>{MARCA}</span></a>
  <div class="hdr__end">
    <button class="hdr__pill" type="button" aria-haspopup="dialog" aria-controls="menu" data-menu-open>{roll('Menú')}<span class="sr">Abrir menú</span></button>
    <a class="hdr__dot" href="{wa('Hola ZAVALA, me interesan sus bolsas.')}" target="_blank" rel="noopener" aria-label="Escríbenos por WhatsApp">{ICON_WA}</a>
  </div>
</header>
<dialog class="menu" id="menu" aria-label="Menú">
  <div class="menu__bar">
    <span class="menu__brand">{svg('ojo', 'hdr__eye')}<span>{MARCA}</span></span>
    <button class="hdr__pill menu__close" type="button" data-menu-close>{roll('Cerrar')}<span class="sr">Cerrar menú</span></button>
  </div>
  <div class="menu__in">
    <nav aria-label="Principal"><ul class="menu__nav">{nav}</ul></nav>
    <div class="menu__side">
      <p class="menu__label">Las piezas</p>
      <ul class="menu__pieces">{piezas}</ul>
      <p class="menu__label">Escríbenos</p>
      <p class="menu__contact"><a href="{wa('Hola ZAVALA, me interesan sus bolsas.')}" target="_blank" rel="noopener">WhatsApp {TELEFONO_VISIBLE}</a><br><a href="https://www.instagram.com/{INSTAGRAM}/" target="_blank" rel="noopener">@{INSTAGRAM}</a></p>
    </div>
  </div>
</dialog>"""


def umami():
    """Script de estadísticas; solo cuenta visitas en el dominio publicado (no en pruebas locales)."""
    if not UMAMI_ID:
        return ""
    from urllib.parse import urlparse
    return (f'\n<script defer src="https://cloud.umami.is/script.js" data-website-id="{e(UMAMI_ID)}" '
            f'data-domains="{urlparse(SITE_URL).hostname}"></script>')


def evento(nombre, pieza=""):
    """Atributos para contar un clic como evento en Umami (sin datos personales)."""
    if not UMAMI_ID:
        return ""
    return f' data-umami-event="{e(nombre)}"' + (f' data-umami-event-pieza="{e(pieza)}"' if pieza else "")


def ver(ruta):
    """Huella corta del archivo: cambia cuando cambia el archivo, así el navegador no usa una copia vieja."""
    import hashlib
    with open(os.path.join(ROOT, ruta), "rb") as f:
        return hashlib.md5(f.read()).hexdigest()[:8]


NUMEROS = ("Cero Un Dos Tres Cuatro Cinco Seis Siete Ocho Nueve Diez Once Doce Trece Catorce Quince Dieciséis "
           "Diecisiete Dieciocho Diecinueve Veinte Veintiún Veintidós Veintitrés Veinticuatro Veinticinco").split()


def cuantos(n):
    """Número de piezas en palabras para el título de la colección («Doce diseños»)."""
    return NUMEROS[n] if n < len(NUMEROS) else str(n)


def newsletter(pre):
    """Formulario corto para dejar nombre y correo (se guarda en Google Sheets)."""
    if not FORM_URL:
        return ""
    return f"""  <form class="nl" action="{e(FORM_URL)}" method="post" data-nl>
    <div class="nl__txt">
      <p class="ftr__label">Novedades</p>
      <p class="nl__lead">Déjanos tu nombre y correo y te avisamos cuando haya piezas nuevas o vuelva un diseño.</p>
    </div>
    <div class="nl__form">
      <div class="nl__fields">
        <label class="nl__f"><span>Nombre</span><input name="nombre" autocomplete="name" required maxlength="100"></label>
        <label class="nl__f"><span>Correo</span><input type="email" name="correo" autocomplete="email" required maxlength="200"></label>
        <button class="nl__btn" type="submit">Suscribirme</button>
      </div>
      <p class="nl__hp" aria-hidden="true"><label>No llenar este campo <input name="empresa" tabindex="-1" autocomplete="off"></label></p>
      <label class="nl__ok"><input type="checkbox" name="acepto" value="si" required><span>Acepto el <a href="{pre}privacidad/">aviso de privacidad</a>.</span></label>
      <p class="nl__msg" role="status" aria-live="polite"></p>
    </div>
  </form>
"""


def footer(pre):
    y = date.today().year
    home = pre or "./"
    nav = "".join(f'<li><a href="{pre + h if h else home}">{n}</a></li>' for n, h in NAV)
    return f"""<footer class="ftr">
  <div class="ftr__logo">{svg('zavala', 'ftr__word', MARCA)}</div>
  <div class="ftr__grid">
    <div class="ftr__col">
      <p class="ftr__label">© {y} {MARCA}</p>
      <p>Bolsas de autor hechas a mano con retazos textiles.<br>Diseño de Lili Romo.</p>
    </div>
    <nav class="ftr__col" aria-label="Pie de página"><ul class="ftr__nav">{nav}</ul></nav>
    <div class="ftr__col">
      <p class="ftr__label">Taller</p>
      <p><a href="{MAPA}" target="_blank" rel="noopener">{e(DIRECCION.replace(', Aguascalientes', '<br>Aguascalientes')).replace('&lt;br&gt;', '<br>')}</a></p>
      <p class="ftr__label">Teléfono</p>
      <p><a href="tel:+52{TELEFONO_VISIBLE.replace(' ', '')}">{TELEFONO_VISIBLE}</a></p>
    </div>
    <div class="ftr__col">
      <p class="ftr__label">Síguenos</p>
      <p><a href="https://www.instagram.com/{INSTAGRAM}/" target="_blank" rel="noopener">@{INSTAGRAM}</a></p>
      <p class="ftr__ask">¿Te enamoraste de una pieza? Escríbenos y te contamos si sigue disponible.</p>
      <p><a class="ftr__mail" href="mailto:{CORREO}">{CORREO}</a></p>
    </div>
  </div>
{newsletter(pre)}  <div class="ftr__bottom">
    <a href="{pre}privacidad/">Aviso de privacidad</a>
    <a href="{pre}terminos/">Términos y condiciones</a>
    <span>Hecho a mano en Aguascalientes, México</span>
  </div>
</footer>"""


def pcard(q, pre, cls="", sizes="(min-width: 1100px) 22vw, (min-width: 700px) 36vw, 70vw"):
    """Tarjeta de pieza: bolsa recortada sobre su color; al pasar el cursor el fondo toma el color
    de la pieza, la bolsa se inclina y caen los colores de su paleta."""
    c = colores(q)
    n = PIEZAS.index(q) + 1
    bag = img(f"{q['slug']}/recorte", pre, "", sizes, "pc__bag", extra=f' style="view-transition-name:bag-{q["slug"]}"')
    return f"""<a class="pc{(' ' + cls) if cls else ''}" href="{pre}piezas/{q['slug']}/" data-cursor="Ver pieza" data-dots="{','.join(q['paleta'])}" style="--pc-bg:{c['tint']};--pc-hv:{c['t']};--pc-on:{on(c['t'])};--pc-k:{c['k']}">
  <span class="pc__top"><span class="pc__name">{e(q['nombre'])}</span><span class="pc__num">{n:02d}</span></span>
  <span class="pc__phys" aria-hidden="true"></span>
  <span class="pc__media">{bag}</span>
</a>"""


# ---------------------------------------------------------------------------
# Inicio
# ---------------------------------------------------------------------------
def home():
    pre = ""
    cards = "\n".join(pcard(p, pre, "reveal") for p in PIEZAS)
    vids = [p for p in PIEZAS if p.get("video")]
    videos = "\n".join(f"""<a class="float reveal" href="piezas/{p['slug']}/" data-cursor="Ver pieza" style="--c1:{colores(p)['t']};--d:{k * .12}s">
  <video src="assets/video/{p['slug']}.mp4" poster="assets/video/{p['slug']}-poster.webp" muted loop playsinline preload="none" data-autoplay aria-label="{e(p['nombre'])} en movimiento" width="720" height="964"></video>
  <span class="float__name">{e(p['nombre'])}</span>
</a>""" for k, p in enumerate(vids))
    marquee_txt = "Stock limitado ● Hecho a mano en Aguascalientes ● Del retazo a la pieza de autor ● Style made permanent ● "
    body = f"""
<section class="hero" aria-labelledby="hero-t">
  <div class="hero__eyes">{img('marca/ojos', pre, '', '100vw', 'hero__eyesimg', eager=True, extra=' data-parallax="0.08"')}</div>
  <div class="hero__row wrap"><span data-reveal="lines" data-reveal-trigger="load" data-reveal-delay=".5">Bolsas de autor · Hecho en México</span><span data-reveal="lines" data-reveal-trigger="load" data-reveal-delay=".6">Style made permanent</span></div>
  <h1 id="hero-t" class="hero__title wrap">{svg('zavala', 'hero__word', MARCA)}</h1>
  <div class="hero__foot wrap">
    <p class="hero__lead" data-reveal="lines" data-reveal-trigger="load" data-reveal-delay=".8">Bolsas de autor en stock limitado, bordadas a mano a partir de retazos que la industria textil iba a tirar.</p>
    <a class="btn" href="#coleccion">Ver la colección {ARROW}</a>
  </div>
</section>

<div class="marquee" aria-hidden="true"><div class="marquee__track"><span>{marquee_txt * 2}</span><span>{marquee_txt * 2}</span></div></div>

<section class="story wrap" id="historia" aria-labelledby="historia-t">
  <figure class="story__fig reveal"><div data-parallax="-0.06">{img('marca/retrato', pre, 'Mujer con blusa de satín y bolsa ZAVALA de piel de vaca con fleco negro', '(min-width: 900px) 40vw, 90vw')}</div></figure>
  <div class="story__txt">
    <span class="rhombus" aria-hidden="true"></span>
    <h2 id="historia-t" class="h2" data-reveal="chars">Diseñadora textil mexicana.</h2>
    <p class="big" data-reveal="lines">Un día me di cuenta del gran desperdicio de tela que surge dentro de la industria textil, un pensamiento que me motivó a buscar una forma de corregirlo.</p>
    <p data-reveal="lines">Desde hace 9 años persigo el objetivo de crear, con sustentabilidad y creatividad, piezas de autor hechas a mano. Estos diseños nacen de mi deseo de hacer algo por el medio ambiente y de preservar lo artesanal.</p>
    <div class="story__sign reveal">{svg('lili-romo', 'sign', 'Firma de la diseñadora')}{dots(['#1e1e1e', '#908b80', '#c8c0b0'], 'dots dots--lg')}</div>
  </div>
</section>

<section class="coll" id="coleccion" aria-labelledby="coleccion-t">
  <div class="coll__head wrap">
    <span class="rhombus" aria-hidden="true"></span>
    <h2 id="coleccion-t" class="hero-t" data-reveal="chars">{cuantos(len(PIEZAS))} diseños,<br>stock limitado</h2>
    <p class="coll__note" data-reveal="lines">Cada diseño se hace en pocas piezas. Pregúntanos por WhatsApp si está disponible.</p>
  </div>
  <div class="pgrid wrap">
{cards}
  </div>
</section>

<section class="motion" aria-labelledby="motion-t">
  <div class="wrap motion__head">
    <h2 id="motion-t" class="h2" data-reveal="chars">En movimiento</h2>
    <p class="motion__sub" data-reveal="lines">Insectos de hilo dorado, flecos que no se quedan quietos.</p>
  </div>
  <div class="motion__row wrap">
{videos}
  </div>
</section>

<section class="why" id="por-que-no" aria-labelledby="why-t">
  <div class="why__eyes" data-parallax="0.1">{img('marca/ojos', pre, '', '100vw', 'why__img')}</div>
  <div class="wrap why__in">
    <p class="why__lead" data-reveal="lines">No creamos más desperdicio.<br>Creamos algo nuevo a partir de él.</p>
    <h2 id="why-t" class="why__title reveal">{svg('por-que-no', 'why__word', '¿Por qué no?')}</h2>
    <ul class="why__list">
      <li class="reveal"><b>Retazo</b><span>Telas sobrantes de la industria: terciopelos, brocados, encajes, mezclilla.</span></li>
      <li class="reveal" style="--d:.1s"><b>Mano</b><span>Bordado, pedrería y armado a mano, pieza por pieza.</span></li>
      <li class="reveal" style="--d:.2s"><b>Limitada</b><span>Cada diseño depende de los retazos que hay, por eso se hacen pocas piezas.</span></li>
    </ul>
  </div>
</section>

<section class="contact wrap" id="contacto" aria-labelledby="contacto-t">
  <h2 id="contacto-t" class="contact__title reveal">{svg('contacto', 'contact__word', 'Contacto')}</h2>
  {dots(['#1e1e1e', '#1e1e1e', '#1e1e1e'], 'dots dots--xl reveal')}
  <p class="contact__lead" data-reveal="lines">¿Te enamoraste de una pieza? Escríbenos y te contamos si sigue disponible.</p>
  <a class="btn btn--xl reveal" href="{wa('Hola ZAVALA, me interesan sus bolsas.')}" target="_blank" rel="noopener">{ICON_WA}<span>Escríbenos por WhatsApp</span></a>
  <ul class="contact__list reveal">
    <li><a href="tel:+52{TELEFONO_VISIBLE.replace(' ', '')}">{TELEFONO_VISIBLE}</a></li>
    <li><a href="mailto:{CORREO}">{CORREO}</a></li>
    <li><a href="https://www.instagram.com/{INSTAGRAM}/" target="_blank" rel="noopener">@{INSTAGRAM}</a></li>
    <li><a href="{MAPA}" target="_blank" rel="noopener">{DIRECCION}</a></li>
  </ul>
</section>
"""
    ld = {"@context": "https://schema.org", "@type": "Organization", "name": MARCA, "url": SITE_URL + "/",
          "logo": SITE_URL + "/assets/icons/icon-512.png", "email": CORREO, "telephone": "+52 " + TELEFONO_VISIBLE,
          "sameAs": [f"https://www.instagram.com/{INSTAGRAM}/"],
          "address": {"@type": "PostalAddress", "streetAddress": "Calle Juan de Montoro 447", "addressLocality": "Aguascalientes",
                      "addressRegion": "Ags.", "postalCode": "20000", "addressCountry": "MX"}}
    return layout(pre=pre, path="", title="ZAVALA · Bolsas de autor hechas a mano con retazos textiles",
                  desc="Bolsas de autor en stock limitado, bordadas a mano en Aguascalientes a partir de retazos textiles. Conoce la colección de ZAVALA.",
                  body=body, body_cls="is-home", jsonld=ld)


# ---------------------------------------------------------------------------
# Página de cada pieza (estructura y animaciones inspiradas en la referencia:
# título gigante, objeto que flota y sube al hacer scroll, ficha en columnas,
# carrusel de fotos que se arrastra y carrusel de "otras piezas")
# ---------------------------------------------------------------------------
def pieza(idx):
    p = PIEZAS[idx]
    pre = "../../"
    slug, nombre = p["slug"], p["nombre"]
    c = colores(p)
    total = len(PIEZAS)
    msg = f"Hola ZAVALA, me interesa la pieza «{nombre}». ¿Sigue disponible?"
    rec = IMGS[f"{slug}/recorte"][-1]
    bag = img(f"{slug}/recorte", pre, p["fotos"][0]["alt"], "(max-width: 1024px) 70vw, 36vw", "ph__img", eager=True,
              extra=f' style="view-transition-name:bag-{slug}"')

    # Carrusel: video (si hay) y todas las fotos
    slides = []
    if p.get("video"):
        slides.append(f'<figure class="ps__slide"><video class="ps__img" src="{pre}assets/video/{slug}.mp4" poster="{pre}assets/video/{slug}-poster.webp" '
                      f'muted loop playsinline preload="none" data-autoplay width="720" height="964" aria-label="{e(nombre)} en movimiento"></video></figure>')
    for i, f in enumerate(p["fotos"]):
        full = pre + IMGS[f"{slug}/{i}"][-1]["src"]
        slides.append(f'<figure class="ps__slide" data-full="{full}" data-alt="{e(f["alt"])}">'
                      f'{img(f"{slug}/{i}", pre, f["alt"], "(max-width: 1024px) 80vw, 40vw", "ps__img")}</figure>')
    det = "".join(f"<li>{e(d)}</li>" for d in p["detalles"])
    pal = "".join(f'<li style="--c:{h}"><span class="sr">{h}</span></li>' for h in p["paleta"])
    orden = PIEZAS[idx + 1:] + PIEZAS[:idx]
    otros = "\n".join(pcard(q, pre, sizes="(min-width: 1025px) 25vw, (min-width: 600px) 40vw, 85vw") for q in orden)

    body = f"""
<article class="pz">
  <section class="ph" data-ph style="--ar:{rec['w']}/{rec['h']}">
    <div class="ph__stage" data-ph-stage>
      <h1 class="ph__title" data-ph-title data-reveal="chars" data-reveal-trigger="load" data-reveal-delay=".15">{e(nombre)}</h1>
      <div class="ph__meta" data-ph-meta>
        <p class="ph__mi ph__mi--l" data-reveal="lines" data-reveal-trigger="load" data-reveal-delay=".55"><a href="{pre}#coleccion">Pieza {idx + 1:02d} <br>de {total}</a></p>
        <p class="ph__mi ph__mi--r" data-reveal="lines" data-reveal-trigger="load" data-reveal-delay=".65">Hecha a mano en <br>Aguascalientes – México</p>
      </div>
      <div class="ph__bag" data-ph-bag>{bag}</div>
    </div>
  </section>

  <section class="pi wrap" aria-label="Sobre la pieza">
    <span class="rhombus" aria-hidden="true"></span>
    <p class="pi__cta reveal"><a class="cta" href="{wa(msg)}" target="_blank" rel="noopener"{evento('La quiero', nombre)}>{ICON_WA}<span>La quiero · Preguntar por WhatsApp</span></a></p>
    <p class="pi__lead" data-reveal="lines">{e(p['lead'])}</p>
    <p class="pi__text" data-reveal="lines">{e(p['texto'])}</p>
    <p class="pi__after" data-reveal="lines"><strong>Stock limitado:</strong> hecha a mano con retazos textiles. Pregúntanos por WhatsApp si está disponible.</p>
  </section>

  <section class="pm wrap" aria-label="Ficha">
    <div class="pm__inner">
      <div class="pm__col reveal"><h2 class="pm__label">Detalles</h2><ul class="pm__value">{det}</ul></div>
      <div class="pm__col reveal" style="--d:.08s"><h2 class="pm__label">Paleta</h2><ul class="pm__dots">{pal}</ul></div>
      <div class="pm__col reveal" style="--d:.16s"><h2 class="pm__label">Disponibilidad</h2><p class="pm__value">Stock limitado</p></div>
    </div>
  </section>

  <section class="ps" aria-label="Fotos de {e(nombre)}" data-ps>
    <p class="sr" id="ps-help">Carrusel de fotos. Usa las flechas izquierda y derecha para moverte; Enter amplía la foto.</p>
    <div class="ps__track" tabindex="0" aria-describedby="ps-help" data-cursor="Arrastra" data-ps-track>
      {''.join(slides)}
    </div>
  </section>

  <section class="op" aria-labelledby="op-t">
    <h2 id="op-t" class="op__title" data-reveal="chars">Otras<br>piezas</h2>
    <div class="op__track" data-drag-track tabindex="0" aria-label="Carrusel de otras piezas">
{otros}
    </div>
  </section>
</article>
"""
    fab = (f'<a class="fab" href="{wa(msg)}" target="_blank" rel="noopener" data-fab{evento("WhatsApp flotante", nombre)}>{ICON_WA}'
           f'<span>Preguntar por {e(nombre)}</span></a>')
    ld = {"@context": "https://schema.org", "@type": "Product", "name": nombre, "description": p["lead"],
          "image": [SITE_URL + "/" + IMGS[f"{slug}/{i}"][-1]["src"] for i in range(len(p["fotos"]))],
          "brand": {"@type": "Brand", "name": MARCA}, "url": f"{SITE_URL}/piezas/{slug}/"}
    return layout(pre=pre, path=f"piezas/{slug}/", title=f"{nombre} · Bolsa de autor ZAVALA",
                  desc=p["lead"][:158], body=body, og_img=f"assets/og/{slug}.jpg", body_cls="is-pieza",
                  colors=c, jsonld=ld, extra_end=fab)


# ---------------------------------------------------------------------------
# Páginas legales (BORRADOR: revísalas con un abogado antes de publicar)
# ---------------------------------------------------------------------------
def legal(slug, title, desc, inner):
    pre = "../"
    body = f"""<section class="legal wrap">
  <p class="eyebrow">Legal</p>
  <h1 class="display">{e(title)}</h1>
  <div class="legal__body">{inner}</div>
</section>"""
    return layout(pre=pre, path=f"{slug}/", title=f"{title} · {MARCA}", desc=desc, body=body, body_cls="is-legal")


if FORM_URL:
    AV_INTRO = "Este sitio no usa cookies ni muestra publicidad." if UMAMI_ID else "Este sitio no usa cookies y no instala herramientas de analítica ni publicidad."
    AV_DATOS = ("Tratamos los datos que nos das de dos formas: tu nombre y correo, si los dejas en el formulario de novedades "
                "del pie de página, y los que nos compartes cuando nos escribes por WhatsApp, correo o Instagram: nombre, "
                "teléfono o usuario, correo y, si haces un pedido, dirección de envío. Si te suscribes, además "
                "guardamos tu nombre de pila solo en tu propio navegador (almacenamiento local; no es una cookie) para "
                "saludarte cuando vuelvas y ponerlo en tu mensaje de WhatsApp. Ese dato no se envía a ningún lado y "
                "puedes borrarlo cuando quieras con «¿No eres tú?» en el pie de página o borrando los datos del sitio "
                "en tu navegador.")
    AV_FIN = (" Si te suscribes a las novedades, usamos tu nombre y correo solo para avisarte de piezas nuevas "
              "o de diseños que vuelven a estar disponibles.")
    AV_GOOGLE = ("Los contactos del formulario de novedades se guardan en una hoja de cálculo privada de Google "
                 "(Google Sheets), que solo nosotros consultamos. ")
    AV_BAJA = (" Los datos del formulario de novedades los guardamos mientras sigas suscrita; puedes darte de baja "
               "cuando quieras escribiéndonos y los borramos.")
else:
    AV_INTRO = ("Este sitio no tiene formularios, no usa cookies ni muestra publicidad." if UMAMI_ID else
                "Este sitio no tiene formularios, no usa cookies y no instala herramientas de analítica ni publicidad.")
    AV_DATOS = ("Solo tratamos los datos que tú nos compartes cuando nos escribes por "
                "WhatsApp, correo o Instagram: nombre, teléfono o usuario, correo y, si haces un pedido, dirección de envío.")
    AV_FIN = AV_GOOGLE = AV_BAJA = ""

AV_STATS = ("<p>Para saber cuántas personas visitan el sitio, contamos las visitas de forma anónima con Umami: "
            "la página que ves, el sitio del que llegas (por ejemplo, Instagram), tu país y ciudad aproximados, "
            "el tipo de dispositivo y navegador, y si tocas el botón de WhatsApp de una pieza. Umami no usa cookies, "
            "no guarda tu dirección IP y no nos dice quién eres.</p>") if UMAMI_ID else ""
AV_UMAMI = "Las estadísticas anónimas de visitas se procesan en Umami (umami.is). " if UMAMI_ID else ""

PRIVACIDAD = f"""
<p class="legal__upd">Última actualización: {date.today().strftime('%d/%m/%Y')}</p>
<h2>1. Responsable</h2>
<p>Liliana Romo (Lili Romo Taller de Diseño), quien comercializa la marca {MARCA}, con domicilio en {DIRECCION}, es responsable del tratamiento de tus datos personales. Contacto: <a href="mailto:{CORREO}">{CORREO}</a>.</p>
<h2>2. Qué datos tratamos</h2>
<p>{AV_INTRO} {AV_DATOS}</p>{AV_STATS}
<h2>3. Para qué los usamos</h2>
<p>Para responder tus preguntas, confirmar la disponibilidad de una pieza, acordar el pago y hacer el envío.{AV_FIN} No usamos tus datos para otros fines ni los vendemos.</p>
<h2>4. Con quién los compartimos</h2>
<p>Únicamente con la paquetería que entrega tu pedido y, si pagas con tarjeta, con la plataforma de pago (como PayPal o Mercado Pago). Los pagos se procesan en esas plataformas seguras: {MARCA} no guarda tus datos bancarios ni de tarjeta. {AV_GOOGLE}{AV_UMAMI}WhatsApp, Instagram y el proveedor de correo tienen sus propias políticas de privacidad.</p>
<h2>5. Cuánto tiempo los guardamos</h2>
<p>Los conservamos hasta 12 meses después de tu última compra o mensaje. Después los eliminamos, salvo los datos que la ley fiscal nos obligue a guardar por más tiempo.{AV_BAJA}</p>
<h2>6. Tus derechos (ARCO)</h2>
<p>Puedes pedir el acceso, rectificación, cancelación u oposición al uso de tus datos, así como revocar tu consentimiento, escribiendo a <a href="mailto:{CORREO}">{CORREO}</a>. Te responderemos en un plazo máximo de 20 días hábiles.</p>
<h2>7. Alojamiento del sitio</h2>
<p>Este sitio se aloja en GitHub Pages. Como cualquier servidor web, GitHub puede registrar datos técnicos de la visita (como la dirección IP) por motivos de seguridad, de acuerdo con su propia política de privacidad.</p>
<h2>8. Cambios</h2>
<p>Si este aviso cambia, publicaremos la nueva versión en esta misma página.</p>
"""

TERMINOS = f"""
<p class="legal__upd">Última actualización: {date.today().strftime('%d/%m/%Y')}</p>
<h2>1. Qué ofrece este sitio</h2>
<p>Este sitio muestra las piezas de {MARCA}. Es un catálogo informativo: no se realizan compras ni pagos dentro de la página. Los pedidos se acuerdan directamente por WhatsApp, correo o Instagram.</p>
<h2>2. Piezas hechas a mano y stock limitado</h2>
<p>Cada bolsa está hecha a mano con retazos textiles. Algunos diseños pueden volver a hacerse, pero siempre en pocas piezas y con ligeras diferencias de tela, color o bordado entre una y otra. Las fotos son de piezas reales, pero los colores pueden variar ligeramente según tu pantalla. La disponibilidad se confirma al momento de escribirnos.</p>
<h2>3. Precios y pago</h2>
<p>Los precios están en pesos mexicanos y te los confirmamos por WhatsApp o correo al consultar la disponibilidad de la pieza. Aceptamos tarjeta de crédito o débito, PayPal y pagos fuera de línea (transferencia o depósito bancario). Los pagos con tarjeta se procesan a través de plataformas seguras de terceros, como PayPal o Mercado Pago.</p>
<h2>4. Envíos</h2>
<p>Enviamos con paqueterías rastreables y confiables, en un empaque especial que protege el bordado durante el trayecto. Siempre te compartimos tu número de guía. Las piezas disponibles se envían en 3 a 5 días hábiles; para los diseños personalizados, te avisamos la fecha de envío cuando la pieza esté terminada en el taller. El costo de envío depende del destino, corre por cuenta de quien compra y te lo informamos antes de pagar. Una vez que el paquete está en manos de la paquetería, la responsabilidad del traslado pasa a la empresa transportista.</p>
<h2>5. Cambios y devoluciones</h2>
<p>Si no estás satisfecha con una pieza disponible (no personalizada), puedes pedir un cambio o devolución dentro de los 7 días naturales siguientes a recibirla. La bolsa debe regresar sin usar, con sus etiquetas originales y en el mismo empaque protector. Los gastos de envío de regreso al taller corren por tu cuenta. Si se cumplen las condiciones, procesamos el reembolso o el cambio en un plazo de 10 días hábiles.</p>
<p>Los diseños personalizados o hechos a medida no tienen cambio ni devolución, salvo que presenten un defecto de fabricación comprobable. Al ser piezas hechas a mano, las ligeras variaciones de color o de patrón son parte de su carácter y no se consideran defecto. Si tu pedido llega dañado o incompleto, escríbenos de inmediato con fotos del daño y le daremos prioridad.</p>
<h2>6. Cuidado de las piezas</h2>
<p>Cada pieza está hecha a mano con telas delicadas, bordados y detalles que merecen cariño. Guárdala en un lugar seco, lejos del sol directo y la humedad, de preferencia dentro de una bolsa de tela y rellena con papel para que conserve su forma. No la laves ni la mojes: límpiala con un paño suave y seco, sin tallar, y para manchas acude a una tintorería de confianza. Cuida que los flecos, cuentas y bordados no se atoren ni se jalen, mantén las cadenas lejos de perfumes y cremas, y evita cargarla con más peso del necesario. Si algún detalle se suelta, escríbenos y lo revisamos.</p>
<h2>7. Propiedad intelectual</h2>
<p>Los diseños, fotografías, textos y la marca {MARCA} pertenecen a su titular. No se permite su copia o uso comercial sin autorización.</p>
<h2>8. Contacto</h2>
<p>Dudas sobre estos términos: <a href="mailto:{CORREO}">{CORREO}</a>.</p>
"""


def notfound():
    b = BASE_PATH
    body = f"""<section class="nf wrap">
  <p class="eyebrow">Error 404</p>
  <h1 class="display">Esta página<br>se fue con el viento.</h1>
  <p class="big">La colección sigue aquí, hecha a mano y en stock limitado.</p>
  <a class="btn btn--xl" href="{b}">Volver al inicio {ARROW}</a>
</section>"""
    # La 404 puede servirse desde cualquier ruta, por eso usa rutas absolutas.
    out = layout(pre=b, path="404.html", title=f"Página no encontrada · {MARCA}",
                 desc="La página que buscas no existe.", body=body, body_cls="is-404")
    return out.replace('<meta name="viewport"', '<meta name="robots" content="noindex">\n<meta name="viewport"', 1)


def write(rel, content):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)


def main():
    write("index.html", home())
    for i, p in enumerate(PIEZAS):
        write(f"piezas/{p['slug']}/index.html", pieza(i))
    write("privacidad/index.html", legal("privacidad", "Aviso de privacidad", f"Cómo trata {MARCA} tus datos personales.", PRIVACIDAD))
    write("terminos/index.html", legal("terminos", "Términos y condiciones", f"Condiciones de uso del sitio y de los pedidos de {MARCA}.", TERMINOS))
    write("404.html", notfound())
    urls = [""] + [f"piezas/{p['slug']}/" for p in PIEZAS] + ["privacidad/", "terminos/"]
    hoy = date.today().isoformat()
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
          "".join(f"  <url><loc>{SITE_URL}/{u}</loc><lastmod>{hoy}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: {BASE_PATH}_fuente/\n\nSitemap: {SITE_URL}/sitemap.xml\n")
    write("site.webmanifest", json.dumps({"name": MARCA, "short_name": MARCA, "start_url": BASE_PATH, "display": "standalone",
                                          "background_color": "#f2f0ec", "theme_color": "#1e1e1e",
                                          "icons": [{"src": "assets/icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
                                                    {"src": "assets/icons/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, indent=1))
    print(f"Listo: {len(urls) + 1} páginas para {SITE_URL}")


if __name__ == "__main__":
    main()
