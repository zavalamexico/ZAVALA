#!/usr/bin/env python3
"""Prepara las imágenes (y el video) de una bolsa para el sitio de ZAVALA.

Uso (desde la carpeta del sitio):

    python3 _fuente/agregar_pieza.py <slug> --fotos frente.jpg detalle.jpg ... [opciones]

  <slug>            nombre corto de la pieza, en minúsculas y con guiones (ej. "luna-de-miel").
                    Debe ser igual al "slug" de la pieza en _fuente/piezas.json.
  --fotos           fotos del carrusel, en orden. La PRIMERA también se usa para el recorte,
                    salvo que indiques --recorte.
  --recorte         (opcional) PNG con fondo transparente ya recortado, o una foto distinta
                    de la que se quitará el fondo. Si no se da, se recorta la primera foto.
  --video           (opcional) video corto de la bolsa (mp4/mov). Requiere ffmpeg.
  --solo-recorte    rehace solo el recorte (por si no quedó bien) sin tocar fotos ni video.

Qué genera:
  assets/img/piezas/<slug>-<n>-640.webp y -1280.webp   fotos del carrusel
  assets/img/recortes/<slug>-<ancho>.webp              la bolsa sin fondo (900 y 1600 px de alto)
  assets/video/<slug>.mp4 y <slug>-poster.webp         si das --video
  y actualiza _fuente/imagenes.json.

Requisitos:  pip install pillow "rembg[cpu]"   (rembg solo si hay que quitar el fondo)
             ffmpeg (solo para video)
"""
import argparse
import json
import os
import subprocess
import sys

from PIL import Image, ImageOps

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFIESTO = os.path.join(RAIZ, "_fuente", "imagenes.json")


def guardar(im, base, anchos, q=80):
    """Guarda la imagen en WebP en varios anchos; devuelve las entradas del manifiesto."""
    out = []
    for w in anchos:
        if w > im.width * 1.05 and out:
            continue
        r = im if im.width <= w else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        fn = f"{base}-{r.width}.webp"
        r.save(os.path.join(RAIZ, fn), "WEBP", quality=q, method=6)
        out.append({"src": fn, "w": r.width, "h": r.height})
    return out


def abrir(ruta):
    return ImageOps.exif_transpose(Image.open(ruta))


def recortar(ruta, slug):
    im = abrir(ruta)
    if im.mode in ("RGBA", "LA") and im.getchannel("A").getextrema()[0] < 250:
        out = im.convert("RGBA")  # ya viene sin fondo
    else:
        try:
            from rembg import new_session, remove
        except ImportError:
            sys.exit('Falta rembg para quitar el fondo: pip install "rembg[cpu]"  (o pasa un PNG ya recortado con --recorte)')
        print("Quitando el fondo (la primera vez descarga el modelo, tarda un poco)…")
        out = remove(im.convert("RGB"), session=new_session("isnet-general-use"))
    alfa = out.getchannel("A").point(lambda v: 255 if v > 12 else 0)
    out = out.crop(alfa.getbbox())
    os.makedirs(os.path.join(RAIZ, "assets/img/recortes"), exist_ok=True)
    lst = []
    for h in (900, 1600):
        if h == 1600 and out.height < h * 0.8:
            continue
        r = out.resize((round(out.width * h / out.height), h), Image.LANCZOS) if out.height > h else out
        fn = f"assets/img/recortes/{slug}-{r.width}.webp"
        r.save(os.path.join(RAIZ, fn), "WEBP", quality=82, method=6)
        lst.append({"src": fn, "w": r.width, "h": r.height})
    return lst


def video(ruta, slug):
    os.makedirs(os.path.join(RAIZ, "assets/video"), exist_ok=True)
    mp4 = os.path.join(RAIZ, f"assets/video/{slug}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ruta, "-an", "-vf", "scale=720:-2,fps=30",
                    "-c:v", "libx264", "-crf", "27", "-preset", "slow", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", mp4], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-frames:v", "1", "-c:v", "libwebp",
                    "-quality", "78", os.path.join(RAIZ, f"assets/video/{slug}-poster.webp")], check=True)


def borrar(entradas):
    """Quita los archivos de una versión anterior (si se vuelve a correr para la misma pieza)."""
    for x in entradas or []:
        ruta = os.path.join(RAIZ, x["src"])
        if os.path.isfile(ruta):
            os.remove(ruta)


def main():
    ap = argparse.ArgumentParser(description="Prepara las imágenes de una bolsa de ZAVALA.")
    ap.add_argument("slug")
    ap.add_argument("--fotos", nargs="+", default=[])
    ap.add_argument("--recorte")
    ap.add_argument("--video")
    ap.add_argument("--solo-recorte", action="store_true")
    a = ap.parse_args()

    slug = a.slug.strip().lower()
    if not slug.replace("-", "").isalnum():
        sys.exit("El slug solo puede tener letras sin acentos, números y guiones (ej. luna-de-miel).")
    if not a.fotos and not a.recorte:
        sys.exit("Indica las fotos con --fotos (o el recorte con --recorte).")
    for f in a.fotos + [x for x in (a.recorte, a.video) if x]:
        if not os.path.isfile(f):
            sys.exit(f"No encuentro el archivo: {f}")

    man = json.load(open(MANIFIESTO, encoding="utf-8"))

    if not a.solo_recorte:
        os.makedirs(os.path.join(RAIZ, "assets/img/piezas"), exist_ok=True)
        for k in [k for k in man if k.startswith(slug + "/") and k != slug + "/recorte"]:
            borrar(man.pop(k))  # si la pieza ya existía, se reemplazan sus fotos
        for i, f in enumerate(a.fotos):
            im = abrir(f).convert("RGB")
            man[f"{slug}/{i}"] = guardar(im, f"assets/img/piezas/{slug}-{i + 1}", [640, 1280])
            print(f"foto {i + 1}: {os.path.basename(f)} listo")
        if a.video:
            video(a.video, slug)
            print("video listo")

    borrar(man.get(f"{slug}/recorte"))
    man[f"{slug}/recorte"] = recortar(a.recorte or a.fotos[0], slug)
    print("recorte listo:", ", ".join(x["src"] for x in man[f"{slug}/recorte"]))

    json.dump(man, open(MANIFIESTO, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    fotos = len([k for k in man if k.startswith(slug + "/") and k != slug + "/recorte"])
    print(f"\nListo. Ahora agrega (o revisa) la pieza «{slug}» en _fuente/piezas.json con "
          f"{fotos} fotos en \"fotos\" y corre: python3 _fuente/build.py")


if __name__ == "__main__":
    main()
