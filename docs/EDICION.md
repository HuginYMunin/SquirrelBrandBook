# Cómo editar y ampliar el brandbook web

Todo el contenido vive en archivos de texto; la web se genera a partir de ellos con un solo comando.

## Estructura

```
contenido/                 Lo que se edita a mano
  _portada.md              Portada: título, versión, fecha e introducción
  datos/colores.toml       Valores de color (hex, RGB, CMYK, Pantone, escalas)
  00-playbook/             Una carpeta por sección
    _seccion.md            Número y título de la sección (y contenido propio si lo tiene)
  04-color/
    _seccion.md
    4-1-introduccion.md    Una página por subsección
    4-3-sistema-de-acentos.md
src/                       Recursos de la web
  css/                     Estilos, por temas (se unen en uno solo al generar)
  js/app.js                Índice, buscador, visor de figuras y copiar colores
  img/                     Figuras (p063.webp = figura de la página 63 del PDF)
  svg/                     Logotipos
  iconos/                  Iconos de la librería
  fonts/                   Neue Montreal en woff2
tools/
  build.py                 Genera la web en site/
  marcado.py               Lee los archivos de contenido
  componentes.py           Piezas interactivas (colores, logos, descargas…)
  importar_pdf.py          Importa un PDF nuevo del brandbook (solo para versiones nuevas)
site/                      La web generada. Es lo que se publica. No se edita a mano.
```

## Generar la web

```bash
python tools/build.py
```

Borra `site/` y la vuelve a crear entera. Para verla en local:

```bash
python -m http.server 8000 --directory site
```

y abrir http://localhost:8000.

## Añadir una subsección

1. Crea un archivo `.md` dentro de la carpeta de su sección, por ejemplo `contenido/04-color/4-6-accesibilidad.md`.
2. Empieza con la cabecera:

```
---
numero: 4.6
titulo: Accesibilidad
---
```

3. Escribe el contenido (ver «Sintaxis»), genera la web y aparecerá en el índice, en el buscador, en la portada y en el anterior / siguiente.

El orden lo marca `numero`, no el nombre del archivo. La dirección de la página sale del nombre del archivo sin el número (`accesibilidad.html`); si quieres otra, añade `slug: otra-direccion` a la cabecera.

Campos opcionales de la cabecera: `paginas` (páginas del PDF de las que sale, aparece en el pie) y `slug`.

## Añadir una sección

Crea una carpeta con número delante, por ejemplo `contenido/19-sonido/`, y dentro un `_seccion.md`:

```
---
numero: 19.0
titulo: Sonido
---
```

Lo que escribas debajo de la cabecera de `_seccion.md` se muestra tras la portadilla negra de la sección (así está hecho el Playbook).

## Sintaxis

El contenido se organiza en **pliegos**, igual que en el PDF: una columna de texto a la izquierda y una plancha a la derecha.

```
::: pliego
## Etiqueta gris
Texto del párrafo. Puede ocupar varias líneas;
se unen en un solo párrafo hasta la siguiente línea en blanco.

- Elemento de lista
- Otro elemento

1. Paso numerado
2. Otro paso
   1. Subpaso, con tres espacios delante

|  | Alto mínimo |
|---|---|
| Digital | 24 px |
| Impresión | 6 mm |

> Nota en caja pequeña, como las del PDF.
+++
@figura p063.webp | Texto alternativo que describe la figura | Pie opcional
:::
```

- `+++` separa la columna de texto de la plancha.
- Tipos de bloque:
  - `::: pliego` texto a la izquierda y plancha a la derecha.
  - `::: texto` solo texto.
  - `::: lamina` solo plancha, a todo el ancho.
  - `::: descargas` bloque gris de descargas.
- Clases que se añaden detrás del tipo, separadas por espacios:
  - `oscuro` fondo negro.
  - `grande` texto de cuerpo más grande.
  - `completa` lámina de borde a borde.

  Ejemplo: `::: pliego oscuro grande`.

Dentro de la columna de texto:

| Escribes | Sale |
|---|---|
| `## Texto` | Etiqueta gris |
| `# Texto` | Cifra o titular enorme (como «1+1>2») |
| `### Texto` | Titular grande |
| `#### Texto` | Titular grande en gris |
| `- Texto` | Lista |
| `> Texto` | Nota |
| `**texto**` | Negrita |
| `[[texto\|4.3]]` | Enlace a la subsección 4.3 |
| `[[texto\|4.3#blue-network]]` | Enlace a un punto concreto de la 4.3 |
| `[texto](https://…)` | Enlace externo (se abre en otra pestaña) |
| `\# texto` | Escribe un `#` literal al principio |

Fuera de los bloques, `# Título` crea un apartado con su propio enlace (por ejemplo «Registros · Corporativo» dentro de 7.2).

## Componentes

Una línea que empieza por `@` inserta una pieza preparada:

| Componente | Qué hace |
|---|---|
| `@figura archivo \| alt \| pie` | Imagen de `src/img/`, ampliable al pulsarla. El pie es opcional. |
| `@logo logo` | Logotipo de `src/svg/logo.svg` en su panel gris. |
| `@descarga Texto \| enlace` | Botón negro de descarga. Varias líneas seguidas forman una lista. |
| `@colores` | Resumen de toda la paleta (4.1). |
| `@paleta-base` | Cold Black, Absolute White, grises y neutros con sus valores. |
| `@acentos` / `@terciarios` | Fichas de los colores de Business Unit / terciarios. |
| `@matices clave` | Escala de 10 matices y proporción de uso. La clave sale de `colores.toml`, p. ej. `@matices blue-network`. |
| `@proporcion base` / `@proporcion clave` | Barra de proporciones de uso. |
| `@especimen` | Espécimen de Neue Montreal (5.3). |
| `@iconos` | Librería de iconos descargables (6.4). |

Todos los colores se copian al pulsarlos.

### Añadir un componente nuevo

En `tools/componentes.py`, añade un método `c_nombre(self, args)` a la clase `Componentes` que devuelva HTML. A partir de ahí `@nombre argumentos` funciona en cualquier archivo de contenido. Sus estilos van en un archivo nuevo de `src/css/` (se cargan por orden alfabético; `09-anchos.css` debe seguir siendo el último).

## Imágenes

Copia la imagen a `src/img/` (mejor `.webp`, o `.svg` si es vector) y referénciala con `@figura nombre.webp | texto alternativo`. El tamaño se lee del archivo.

El texto alternativo es lo que leen los lectores de pantalla y lo que encuentra el buscador: describe la figura o copia el texto que contiene. Las figuras que vienen del PDF ya lo tienen.

## Colores

Los valores están en `contenido/datos/colores.toml`. Para cambiar un color basta con editar su `hex`, `rgb`, `cmyk` o `pantone`; para su escala, la lista `escala` (10 valores, de 900 a 50). `aa` indica en qué pasos aparece la muestra «Aa» y `marca` cuál es el color de marca (empezando a contar en 0).

## Una versión nueva del PDF

`tools/importar_pdf.py` convierte el PDF en archivos de contenido y figuras. Para una versión nueva:

1. Deja el PDF en `fuente/squirrel_brandbook.pdf` (la carpeta `fuente/` no se sube al repositorio).
2. Revisa las tablas del principio del script, que son las únicas que llevan números de página:
   - `SECCIONES`: qué páginas forman cada subsección.
   - `PLANCHAS`: páginas que se pintan con un componente (colores, logo, espécimen, iconos).
   - `LOGOS`: de qué páginas salen los logotipos.
   - `SOLO_PLANCHA` y `DESCARGAS`.

   Si se ha insertado o quitado una página, todas las siguientes se mueven una posición.
3. `python tools/importar_pdf.py --paginas 63 64` reimporta solo esas páginas.
4. `python tools/importar_pdf.py --sobrescribir` lo reimporta todo.

**Si una subsección cambia de número** (por ejemplo, Descargas pasa de 3.9 a 3.10), el importador crea el archivo nuevo pero no borra el antiguo: hay que borrarlo a mano o saldrá repetida.

**Cuidado:** sin `--sobrescribir`, el importador no toca los archivos que ya existen. Con `--sobrescribir` (o con `--paginas`) machaca los cambios hechos a mano en esos archivos. Si se ha editado contenido, mejor reimportar solo las páginas que cambian y fusionar a mano.

## Publicar

Se sube la carpeta `site/` tal cual a cualquier alojamiento estático. Funciona también abriendo `site/index.html` directamente desde el disco.
