# ZAVALA · notas para Claude

Sitio estático de la marca de bolsas hechas a mano ZAVALA (Lili Romo, Aguascalientes), publicado
con GitHub Pages en https://zavalamexico.github.io/ZAVALA/. Todo el contenido es en español de México.

## Cómo está hecho

- `python3 _fuente/build.py` genera todos los `.html` desde `_fuente/piezas.json` (bolsas) y
  `_fuente/imagenes.json` (imágenes ya preparadas). **No edites los `.html` a mano**: cambia los
  datos o `build.py` y vuelve a generar. Sin dependencias de Python para el build.
- Las páginas usan rutas relativas; solo `404.html` usa la ruta absoluta `/ZAVALA/`.
- Agregar o cambiar una bolsa: sigue `_fuente/agregar-una-bolsa.md` (usa `_fuente/agregar_pieza.py`).
- Imágenes para compartir: `node _fuente/imagenes_sociales.js` (Playwright).
- Diseño y animaciones: `assets/css/zavala.css` y `assets/js/zavala.js` (sin frameworks; Lenis
  para el scroll suave en `assets/js/vendor/`). Las animaciones ligadas al scroll usan CSS
  scroll-driven animations donde existen y JS como respaldo. Respeta `prefers-reduced-motion`.
- Formulario de novedades del pie: envía a un Apps Script de Google Sheets de la dueña
  (`FORM_URL` en `build.py`). Instrucciones en `_fuente/formulario-google-sheets.md`.
- Estadísticas: Umami Cloud de la dueña (`UMAMI_ID` en `build.py`), sin cookies, solo en el dominio publicado.
  Si agregas otro servicio externo o cambia lo que se mide, actualiza el aviso de privacidad.

## Reglas de la dueña

- Publicar directo en `main` (sin pull requests), salvo que pida otra cosa.
- No usar cuentas de Google conectadas a Claude ni guardar datos de visitantes en ningún lado;
  la hoja de contactos es solo de ella. No mandes envíos de prueba al formulario real sin pedirle permiso.
- Las piezas son «stock limitado» (no «pieza única»); la disponibilidad se pregunta por WhatsApp.
- Referencia de estilo: agrumeafarm.it (animaciones y manejo), sin copiar su logo, fuentes ni imágenes.

## Antes de publicar

Genera, sirve con `python3 -m http.server` y revisa en escritorio y en celular (Playwright está
disponible): que no haya errores en consola, que los títulos quepan y que los enlaces funcionen.
