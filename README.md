# ZAVALA · sitio web

Sitio estático (HTML + CSS + JS) para la marca de bolsas ZAVALA. Única librería: Lenis
(scroll suave, MIT), incluida en `assets/js/vendor/`; no se carga nada de servidores externos.
Listo para publicarse gratis en **GitHub Pages**.

## Estructura

```
index.html                 Inicio: historia, colección, videos, manifiesto, contacto
piezas/<nombre>/index.html Una página por bolsa (12)
privacidad/  terminos/     Páginas legales
404.html                   Página de error propia
assets/                    CSS, JS, fuentes, fotos (WebP), videos, íconos, imágenes para compartir
_fuente/                   Datos y generador del sitio (no se publica en Google)
```

## Publicar en GitHub Pages

1. Crea un repositorio en GitHub (por ejemplo `zavala`) y sube todo el contenido de esta carpeta.
2. En el repositorio: **Settings → Pages → Build and deployment → Source: Deploy from a branch**,
   rama `main`, carpeta `/ (root)`. Guarda.
3. En unos minutos el sitio queda en `https://zavalamexico.github.io/ZAVALA/`.
4. En **Settings → Pages** activa **Enforce HTTPS**.
5. Pon la dirección real en `_fuente/build.py` (variable `SITE_URL`) y regenera
   (ver abajo). Esto corrige los enlaces para Google, WhatsApp y redes, el sitemap y la página 404.

¿Dominio propio (ej. `zavala.mx`)? Agrégalo en **Settings → Pages → Custom domain** y usa esa
dirección como `SITE_URL`.

## Editar piezas o textos

**Para agregar o cambiar una bolsa, sigue la guía paso a paso: [`_fuente/agregar-una-bolsa.md`](_fuente/agregar-una-bolsa.md).** El programa `_fuente/agregar_pieza.py` prepara las fotos, el recorte sin fondo y el video.

- Textos, colores y fotos de cada bolsa: `_fuente/piezas.json`. El color del título gigante
  sale solo de la paleta; para elegirlo a mano agrega `"acento": "#hex"` a la pieza.
- Cada pieza usa una foto con el fondo recortado (`assets/img/recortes/`). Si agregas una bolsa
  nueva, necesita su recorte (PNG o WebP con fondo transparente) y su entrada `<nombre>/recorte`
  en `_fuente/imagenes.json`.
- Textos de inicio, contacto y legales: `_fuente/build.py`.
- Después de cualquier cambio:

```bash
python3 _fuente/build.py
```

- Si cambias nombres, colores o fotos, regenera también las imágenes para compartir
  (requiere Node y Playwright):

```bash
node _fuente/imagenes_sociales.js
```

## Revisión antes de publicar (las 20 cosas)

| # | Punto | Estado |
|---|-------|--------|
| 1 | Página de privacidad | ✅ En `/privacidad/`, enlazada en el pie. Conviene que la revise un abogado |
| 2 | Términos y condiciones | ✅ En `/terminos/`, enlazados en el pie, con envíos, cambios y pagos de la tienda anterior. Conviene que los revise un abogado |
| 3 | Secretos fuera del front | ✅ No hay claves ni contraseñas |
| 4 | HTTPS forzado | ⏳ Activar "Enforce HTTPS" en GitHub Pages |
| 5 | Aviso de cookies | ✅ No hace falta: el sitio no usa cookies. El único servicio externo es Umami (estadísticas sin cookies); las fuentes están en el propio sitio |
| 6 | Títulos y descripciones | ✅ Únicos en cada página |
| 7 | Imagen al compartir | ✅ Una imagen Open Graph por página (`assets/og/`) |
| 8 | Favicon | ✅ ICO, SVG, Apple y 192/512 |
| 9 | Sitemap y robots.txt | ✅ Se regeneran con `SITE_URL` |
| 10 | Texto alternativo | ✅ Todas las fotos tienen descripción; las decorativas, vacío |
| 11 | Imágenes comprimidas | ✅ WebP en 2 tamaños + carga diferida; videos de 7.9 MB → ~0.35 MB |
| 12 | Velocidad | ✅ Una sola librería pequeña (Lenis, 22 KB) alojada en el sitio; videos solo se cargan al verse |
| 13 | Contraste | ✅ El color del texto se calcula según el fondo de cada pieza |
| 14 | Móvil | ✅ Revisado a 390 px, sin scroll lateral. Las animaciones se apagan si el sistema pide "reducir movimiento" |
| 15 | 404 propia | ✅ `404.html` |
| 16 | Enlaces rotos | ✅ 0 enlaces internos rotos |
| 17–18 | Formularios / antispam | ✅ Formulario de novedades (nombre + correo) en el pie de página, conectado a una hoja privada de Google Sheets por Apps Script (`FORM_URL` en `_fuente/build.py`). Campo trampa antispam, validación en el script y casilla de aviso de privacidad. Para apagarlo: `FORM_URL=""`. Instrucciones en `_fuente/formulario-google-sheets.md` |
| 19 | Analítica | ✅ Umami Cloud (anónima, sin cookies): visitas, de dónde llegan, país/ciudad aproximados, dispositivo y eventos «La quiero», «WhatsApp flotante» y «Suscripción a novedades». `UMAMI_ID` en `_fuente/build.py`; solo cuenta en el dominio publicado. Mencionada en el aviso de privacidad |
| 20 | Un botón principal | ✅ "Escríbenos / La quiero" por WhatsApp en todas las páginas |

## Créditos

Fuentes: Unbounded y Open Sauce One (SIL Open Font License, ver `assets/fonts/`).
Scroll suave: Lenis (MIT, ver `assets/js/vendor/LENIS-LICENSE.txt`).
