# Squirrel Brand Guidelines

Versión web del manual de marca de Squirrel.

## Publicación

La web ya está generada en la carpeta `site/`. Para publicarla basta con copiar su contenido al servidor; no hay que compilar ni instalar nada.

Es una web estática (HTML, CSS y JavaScript, sin frameworks), así que sirve cualquier servidor de archivos: Apache, Nginx, IIS o un bucket con CDN. No usa base de datos ni ningún lenguaje en el servidor, y no necesita reescrituras de URL porque todos los enlaces apuntan a archivos `.html` concretos.

Las rutas son relativas, de modo que funciona igual en la raíz del dominio que en una subcarpeta (por ejemplo `squirrelmedia.com/brand-guidelines/`) sin cambiar nada.

Algunas cosas a tener en cuenta:

- El servidor tiene que servir `.webp`, `.woff2` y `.svg` con su tipo MIME correcto. Cualquier configuración actual ya lo hace.
- Conviene publicarla con HTTPS. El botón que copia los valores de color usa el portapapeles del navegador, que solo funciona bien en conexiones seguras.
- Los nombres de los archivos de `assets/` no cambian de una versión a otra. Si se pone una caché larga, hay que invalidarla al actualizar, o dejar una caché corta para `app.css`, `app.js`, `busqueda.js` y las imágenes de `assets/img`.
- Ocupa unos 23 MB, casi todo imágenes.

## Servicios externos

No carga nada de terceros: tipografías, imágenes, scripts y buscador están dentro de `site/`. Tampoco tiene analítica ni cookies.

Lo único externo son los botones de las páginas de descargas (2.9, 3.10, 4.5, 5.9, 6.5, 7.6, 8.5, 11.6, 13.3 y 14.6), que enlazan a carpetas compartidas de Dropbox. Si preferís alojar esos archivos en vuestro servidor, se cambian las direcciones en `contenido/*-descargas.md` y se vuelve a generar la web.

Los logotipos y los iconos sí van incluidos y se pueden descargar desde la propia web (`site/assets/svg/` y `site/assets/iconos/`).

## Tipografía

Se usa Neue Montreal, de Pangram Pangram, en `woff2` (`src/fonts/`, copiada en `site/assets/fonts/`). Comprobad que vuestra licencia incluye su uso como fuente web.

## Modificar el contenido

Los textos no se editan en el HTML. Cada página tiene su archivo en `contenido/`, y la web se genera a partir de ellos. Para eso hace falta Python 3.12 o superior:

```bash
pip install -r requirements.txt
python tools/build.py
```

El script vuelve a crear `site/` desde cero, así que lo que se toque a mano dentro de `site/` se pierde.

Para verla en local:

```bash
python -m http.server 8000 --directory site
```

En `docs/EDICION.md` está explicado cómo añadir páginas, imágenes o colores, y en `docs/NOTAS_TECNICAS.md` cómo funciona cada parte del código.

## Estructura

```
site/        web generada, la que se publica
contenido/   textos de cada página y valores de color
src/         estilos, script, imágenes, logotipos, iconos y tipografías
tools/       scripts para generar la web e importar el PDF del manual
docs/        documentación
fuente/      aquí se deja el PDF del manual para importarlo (no se sube al repositorio)
```

## Nueva versión del manual

Cuando haya una versión nueva del PDF, `tools/importar_pdf.py` actualiza los textos de `contenido/` y las imágenes de `src/img/` a partir de él. El PDF se coloca en `fuente/squirrel_brandbook.pdf`; los pasos están en `docs/EDICION.md`.
