# Guía: agregar o cambiar una bolsa

Todo el sitio se arma con un programa a partir de dos archivos de datos. **Nunca se editan a mano
los `.html`**: se cambian los datos y se vuelve a generar.

| Qué | Dónde |
|---|---|
| Textos, colores y fotos de cada bolsa | `_fuente/piezas.json` |
| Lista de imágenes ya preparadas (la llena el programa) | `_fuente/imagenes.json` |
| Textos del inicio, contacto, legales, menú, pie | `_fuente/build.py` |
| Diseño y animaciones | `assets/css/zavala.css`, `assets/js/zavala.js` |

## Qué necesitas de la bolsa

- **Fotos** (3 o 4 está bien), en buena calidad. La **primera** debe ser de frente, con fondo liso
  y la bolsa completa: de ella sale el recorte sin fondo que sube y gira en la página.
- **Video** corto (opcional), vertical, de unos segundos.
- **Nombre**, una frase corta (el *lead*), un párrafo con la historia, 2 a 4 detalles
  (materiales, asa, cierre…) y **3 colores** de la bolsa en formato `#rrggbb`.

## Pasos

### 1. Prepara las imágenes

Pon las fotos en una carpeta fuera del sitio (por ejemplo `~/fotos-luna/`) y corre, desde la
carpeta del sitio:

```bash
pip install pillow "rembg[cpu]"
```

```bash
python3 _fuente/agregar_pieza.py luna-de-miel --fotos ~/fotos-luna/frente.jpg ~/fotos-luna/detalle.jpg ~/fotos-luna/asa.jpg --video ~/fotos-luna/video.mp4
```

- `luna-de-miel` es el **slug**: el nombre en la dirección web
  (`…/piezas/luna-de-miel/`). Minúsculas, sin acentos, con guiones.
- El programa hace las versiones WebP de cada foto, quita el fondo de la primera, convierte el
  video y anota todo en `_fuente/imagenes.json`.
- **Revisa el recorte** en `assets/img/recortes/luna-de-miel-*.webp`. Si no quedó bien
  (le faltó el asa, quedó un pedazo de fondo), recórtalo a mano en cualquier editor, guárdalo
  como PNG con fondo transparente y corre:

```bash
python3 _fuente/agregar_pieza.py luna-de-miel --solo-recorte --recorte ~/fotos-luna/recorte.png
```

### 2. Agrega los textos

Abre `_fuente/piezas.json` y copia el bloque de otra bolsa. El orden de la lista es el orden en
el sitio (Pieza 01, 02…).

```json
{
 "slug": "luna-de-miel",
 "nombre": "Luna de miel",
 "paleta": ["#e9d8b4", "#b5462f", "#2c3b5a"],
 "lead": "Una frase corta que se lee grande, debajo de la bolsa.",
 "texto": "El párrafo con la historia de la pieza: inspiración, técnica, cómo se lleva.",
 "detalles": ["Terciopelo bordado a mano", "Fleco de cuentas", "Asa de cadena dorada"],
 "fotos": [
  {"src": "frente.jpg", "alt": "Bolsa Luna de miel de frente, terciopelo crema con bordado rojo"},
  {"src": "detalle.jpg", "alt": "Detalle del bordado"},
  {"src": "asa.jpg", "alt": "La bolsa colgada del hombro"}
 ],
 "video": "luna-de-miel"
}
```

- `fotos`: **mismo número y mismo orden** que en el paso 1. `src` es solo una nota de qué foto
  era; lo que importa es `alt`, la descripción para quien no puede ver la imagen (y para Google).
- `video`: quítalo si la bolsa no tiene video.
- `paleta`: 3 colores sacados de la bolsa (con el cuentagotas de cualquier editor de fotos).
  El sitio calcula solo el color del título, del fondo y del pie. Si el título no se lee bien,
  agrega `"acento": "#rrggbb"` con el color que quieras para el título.
- El título del inicio («Doce diseños») y el «Pieza 05 de 12» se actualizan solos.

### 3. Genera el sitio y revísalo

```bash
python3 _fuente/build.py
```

```bash
python3 -m http.server 8000
```

Abre <http://localhost:8000/> y revisa la bolsa nueva en computadora y en celular (en el navegador,
herramientas de desarrollador → vista de celular).

Opcional: la imagen que aparece al compartir el enlace por WhatsApp o redes
(`assets/og/<slug>.jpg`) se genera con Node y Playwright:

```bash
node _fuente/imagenes_sociales.js
```

### 4. Publica

Sube los cambios a la rama `main` de GitHub. GitHub Pages publica solo en uno o dos minutos:
<https://zavalamexico.github.io/ZAVALA/>

## Otros cambios comunes

- **Quitar una bolsa:** borra su bloque de `piezas.json` y vuelve a generar. Sus imágenes pueden
  quedarse; no estorban.
- **Cambiar el orden:** mueve los bloques dentro de `piezas.json`.
- **Cambiar fotos de una bolsa:** corre de nuevo el paso 1 con las fotos nuevas (reemplaza las
  anteriores) y ajusta la lista `fotos` en `piezas.json`.
- **WhatsApp, correo, Instagram, dirección:** al inicio de `_fuente/build.py`.
- **Formulario de novedades:** ver `_fuente/formulario-google-sheets.md`. Para apagarlo, deja
  `FORM_URL` vacío en `_fuente/build.py`.

## Para retomar con Claude

Abre una sesión de Claude Code con el repositorio `zavalamexico/ZAVALA`, sube las fotos y di, por
ejemplo: «Agrega la bolsa Luna de miel siguiendo `_fuente/agregar-una-bolsa.md`. Estos son sus
textos y colores…». El archivo `CLAUDE.md` le explica el proyecto.
