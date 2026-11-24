# Notas del código

El código no lleva comentarios; las explicaciones están aquí, con su archivo y su línea. Si cambias un archivo, actualiza las líneas citadas. Cómo se edita el contenido está en `EDICION.md`.

Versión de referencia: brandbook PDF v9 (`squirrel_brandbook_v9.pdf`, 188 páginas). Desde el v5 el pie sigue diciendo «Versión 1.0.3 · Octubre. 2026».

## Flujo general

1. `tools/importar_pdf.py` lee el PDF una sola vez y escribe `contenido/` (texto) y `src/img`, `src/svg`, `src/iconos` (figuras, logos, iconos).
2. A partir de ahí el contenido se edita a mano en `contenido/`.
3. `tools/build.py` lee `contenido/` y `src/` y genera `site/` entera. `site/` no se edita nunca.

## tools/build.py

- **L20 `clave()`:** ordena por número (`"10.2"` va después de `"9.6"`). Por eso el orden no depende del nombre de archivo.
- **L24 `slug_de()`:** la URL sale del nombre del archivo sin el número inicial (`4-3-sistema-de-acentos.md` → `sistema-de-acentos.html`). Se puede forzar con `slug:` en la cabecera.
- **L28 `cargar()`:** cada carpeta `NN-nombre/` es una sección; su `_seccion.md` da número y título y el resto de `.md` son subsecciones.
- **L45 `rutas()`:** monta el recorrido para «Anterior / Siguiente» y el mapa de números para los enlaces `[[texto|4.3]]`.
  - **L54:** si una subsección y su sección comparten número (por ejemplo `7.0 Concepto` y `7.0 Fotografía`), el enlace va a la subsección.
- **L63 `indice()`:** índice lateral. La sección actual se pinta abierta y las demás plegadas.
- **L96 `documento()`:** plantilla común de todas las páginas.
  - **Rutas relativas:** todas las rutas son relativas (`../assets/…`), así la web funciona en cualquier carpeta del servidor y también abierta desde el disco.
- **L164 `pagina_sub()`:**
  - **L168:** si todos los bloques de la página son `oscuro`, la página entera va en negro (5.1 y 5.2). Si solo lo son algunos, esos bloques se pintan como bandas negras.
- **L185 `pagina_inicio()`:** portada, introducción, índice completo y contraportada.
  - La foto de portada es la de la página 1 del PDF sin el título; conserva el logo blanco de la foto, por eso la portada no añade otro.
- **L218 `favicon()`:** cuatro cuadrados del Key Visual (8.2). Desde el v5 ya no se usa la S en iconos y perfiles (2.7).
- **L224 `copiar_recursos()`:**
  - **L226:** borra `site/` completa antes de generar, para que no queden páginas viejas. No guardes nada a mano dentro de `site/`.
  - **L231:** no copia los `.json` de procedencia que acompañan a algunas imágenes.
  - El CSS se une en un solo `app.css` por orden de nombre de archivo.

## tools/marcado.py

- **L21 `en_linea()`:** negrita, enlaces internos y enlaces externos.
  - **L29:** los enlaces internos se resuelven por número; si el número no existe, la generación se detiene con un error (`componentes.py` L69) en vez de dejar un enlace roto.
  - **L33:** cualquier dirección con protocolo (`https:`, `mailto:`…) se abre en pestaña nueva; las demás se tratan como rutas de la propia web.
- **L53 `piezas()`:** convierte las líneas de la columna de texto y de la plancha en HTML.
  - Las líneas seguidas se unen en un párrafo hasta la siguiente línea en blanco.
- **L106 `cuerpo_html()`:**
  - **L127:** el primer `+++` de un bloque separa la columna de texto de la plancha.
  - **L130:** en `::: lamina` todo se trata como plancha.
  - **L147:** los apartados (`# Título`) reciben un `id` único dentro de la página, para poder enlazarlos.
- **L159 `texto_plano()`:** el texto que entra en el buscador. Incluye el texto alternativo de las figuras, que en las importadas es el texto que aparece dentro de la figura del PDF.

## tools/componentes.py

- **L55 `tinta()`:** decide si el texto sobre un color va en Cold Black o en blanco, eligiendo el de más contraste. Se usa en todas las muestras de color.
- **L69:** un `[[texto|número]]` que no existe detiene la generación.
- **L116:** las descargas con dirección externa (Dropbox) se abren en pestaña nueva; las locales se descargan.
- **L179 `c_matices()`:** la escala de 10 pasos.
  - **L182:** los «Aa» van en los pasos que marca `aa` en `colores.toml`, que el importador leyó del PDF.
  - **L183:** la pestaña «Brand» va en el paso `marca`.
- Para añadir un componente, ver `EDICION.md`, «Añadir un componente nuevo».

## tools/importar_pdf.py

Solo hace falta para una versión nueva del PDF. Todos los números de página están en las tablas del principio; el resto del código no lleva ninguno.

- **L19 `SECCIONES`:** qué páginas forman cada subsección. Es una tabla escrita a mano porque el PDF tiene numeraciones contradictorias (ver «Incoherencias del PDF»). Se sigue la numeración de las cabeceras de página, como se decidió con el v4, salvo donde la cabecera es claramente errónea.
- **L153 `PLANCHAS`:** páginas cuya plancha se sustituye por un componente interactivo en lugar de una imagen (colores, logo, especimen, librería de iconos).
  - Las páginas de color e iconos se buscan aquí con `pagina_de()` (L181), así que si se mueven en una versión nueva basta con cambiar esta tabla.
  - Los `@matices` van sin clave: la toma cada página de su rótulo «Matices de …» (L478).
- **L172 `LOGOS`:** páginas de las que se sacan los logotipos vectoriales.
- **L174 `SOLO_PLANCHA`:** páginas donde se descarta la columna de texto porque el texto forma parte del componente (la «Aa Bb» de 5.3).
- **L176 `NO_NOMBRES`:** rótulos de las páginas de color que no son nombres de color.
  - Desde el v6 los nombres van con la segunda palabra en minúscula («Coral agency»), así que se reconocen por posición y no por forma.
  - Cada escala se empareja con su ficha sin distinguir mayúsculas (L574).
- **L178 `DESCARGAS`:** páginas grises de descargas. Sus botones y el enlace «para descargarlo todo» se leen de los hipervínculos del PDF (L440).
- **L262 `clasificar()`:**
  - **L269 (cabeceras):** el número, la sección y la subsección de arriba, y el pie, se reconocen por posición y tamaño (24 px o menos). Así no se confunden con textos grandes que llegan arriba, como el abecedario de 5.1.
  - **L273 (columna de texto):** es columna de texto lo que empieza a menos de 420 px del borde izquierdo y no pisa ningún dibujo. Los pies de foto que empiezan en la plancha (x ≈ 501) se quedan dentro de la figura.
  - **Imágenes:** no se tienen en cuenta en ese cruce porque el PDF guarda las fotos sin recortar y su caja invade la columna aunque no se vea.
- **L280 `parrafos()`:** une líneas en párrafos por cercanía, color y tamaño.
  - **L224:** el PDF usa viñetas «invisibles» (del color del fondo) para sangrar descripciones; esas no generan lista.
  - **L297:** las líneas sangradas tras una viñeta se unen a esa viñeta.
  - Se quitan los guiones de partición a final de línea.
- **L318 `markdown_copia()`:** tamaño 150 o más → `#` (cifra enorme); de 48 a 149 → `###` o `####` si es gris; gris → `##` (etiqueta).
- **L352 `region()`:** la zona de la figura se calcula comparando píxeles con el fondo de la página.
  - **L361:** antes se tapan las cajas del texto de la columna, la nota, la cabecera y el pie, una a una y no como franjas. Así las fotos que llegan al borde de la página (Espacios, Papelería, Merchandising…) no pierden arriba ni abajo la altura de la cabecera o el pie.
  - **L365:** la caja de la nota es la de abajo a la izquierda.
  - Es más fiable que las cajas de los objetos del PDF, que no respetan los recortes.
- **L375 `pulir_region()`:** ajusta los bordes a las guías del PDF (0, 36, 501, 656, 966… y los bordes de la página) cuando caen a menos de 14 px.
- **L391 `doc_limpio()`:** copia del PDF sin cabeceras ni pies, para que no salgan dentro de las figuras.
- **L421 `guardar_figura()`:**
  - **L426:** si la zona no tiene fotos se guarda como SVG, con el texto convertido en trazado.
  - **L410 `svg_fiel()`:** el SVG solo se acepta si, rasterizado, coincide con el PDF (menos del 0,2 % de píxeles distintos). El exportador de SVG pierde los logotipos con transparencias (por ejemplo los de 3.7 en el v7) y entonces se guarda en WebP.
  - **WebP:** si el SVG pasa de 700 KB, no coincide o la zona tiene fotos, se guarda como WebP a hasta 2,5× (L404, con el lado largo de 2400 px como máximo).
- **L522 `colores()`:** lee del PDF los valores de 4.2 a 4.4 y las escalas.
  - **L562:** los grises y neutros se distinguen por su altura en la página de la paleta base.
- **L668 `marcas()`:** logotipos vectoriales de las páginas de `LOGOS` e iconos de la página de `@iconos`.
  - **L685:** los iconos se recortan por sus baldosas grises de 96 px, que son el módulo de 24 de la retícula 6.1.
  - **L693:** desde el v5 los iconos son trazos, no rellenos; se guardan con `stroke` para que cambien de color con el texto.
- **L699 `portada()`:** quita el título y el pie de la página 1 y conserva el logo blanco y el velo oscuro de la foto (L703, `graphics=1`).
- **Re-importar:** sin `--sobrescribir` no se tocan los archivos de `contenido/` que ya existen; con `--sobrescribir` o `--paginas` sí (ver `EDICION.md`).

## src/css

Se unen por orden alfabético; `09-anchos.css` debe ir el último porque contiene los ajustes de pantalla.

- **01-base.css:**
  - **L5:** variables de color (paleta base 4.2), medidas y la curva en S de 10.3, usada en todas las transiciones.
  - **L1-3:** solo se cargan los pesos que se usan (400, 500, 700). Medium es el de lectura (5.2).
- **03-hoja.css:**
  - **L15:** el pliego reproduce el reparto del PDF: columna de texto de hasta 440 px y plancha al lado.
  - **L16:** la columna de texto acompaña al lector mientras baja por la plancha.
  - **L25-28:** páginas enteramente oscuras.
  - **L40, L42:** la cifra enorme y el titular grande.
  - **L53:** la nota imita la caja del PDF, con marcas de esquina hechas con degradados (no son imágenes).
- **04-portada.css:**
  - **L17:** la foto se ancla abajo a la derecha para que el logo que trae la propia foto no se recorte en ningún formato de pantalla.
  - **L30:** en la portada se oculta la fecha del pie porque caería encima de ese logo, como en la página 1 del PDF.
  - **L24-25:** la portada se abre como la «Apertura» de 10.3: el marco crece desde un cuadrado con las cuatro esquinas del Key Visual.
  - Con movimiento reducido no hay animación (`09-anchos.css` L66).
- **05-color.css:**
  - **L15:** las fichas blancas llevan filete para que no se pierdan sobre el fondo.
  - **L30:** la pestaña «Brand» sobresale por arriba, como en el PDF.
- **06-componentes.css:**
  - **L12:** bloque gris de descargas.
  - **L14:** su primera frase va en blanco, como en el PDF.
- **09-anchos.css:**
  - **L1:** por debajo de 1180 px la plancha pasa bajo el texto.
  - **L7:** por debajo de 860 px el índice pasa a un menú a pantalla completa.

## src/js/app.js

- **L8:** abrir y cerrar secciones del índice.
- **L16-18:** recuerda el desplazamiento del índice entre páginas (solo en esa pestaña).
- **L27:** menú en móvil.
- **L56:** copiar al portapapeles con un método antiguo de respaldo cuando el navegador no permite el moderno (por ejemplo, sin foco o sin HTTPS).
- **L68-73:** visor de figuras. Con Ctrl o Cmd se abre la imagen en otra pestaña.
- **L79:** el buscador ignora tildes y mayúsculas.
- **L105:** coincidir en el título vale 10 puntos y en el texto, 1. Hacen falta todas las palabras.
- **L137:** `/` o Ctrl+K enfocan el buscador.

## Incoherencias del PDF

Se respetan tal cual en el texto. Donde afectan a la estructura, se ha decidido así:

| En el PDF | En la web |
|---|---|
| Descargas numeradas 8.13, 12.1 (en Digital), 14.3 (en Presentaciones) y 15.6 (en Papelería) | 8.5, 11.6, 13.3 y 14.6, el siguiente número libre de su sección |
| Dos subsecciones numeradas 3.8 en el v7: «Endosados de autoría» y «Endosados colaborativos» | 3.8 y 3.9; las descargas de Sistema de marca pasan a 3.10 |
| «15.4 Sobre» dentro de Papelería, y «14.4 Carpeta» | 14.4 Sobre y 14.5 Carpeta, como en la portadilla de Papelería |
| 17.1 con la cabecera «Merchandising» | Dentro de Uniformes |
| 3.2 aparece en las páginas 48 y 55, con 3.7 en medio | Las dos páginas juntas en 3.2 |
| No hay 7.4; la portadilla dice «7.5 Dont’s» y la página «Qué no» | 7.5 Qué no |
| Portadillas con títulos distintos a las páginas: «1.1 Qué es Squirrel», «1.3 Squirrel y sus verticales», «9.3 Contrastes» | Se usa el de la página: «Una identidad que conecta», «El ecosistema Squirrel», «Complemento» |
| Portadilla de Audiovisual con «101.4» | 10.4 |
| Portadilla de Logotipo sin 2.8 ni 2.9; la de Tipografía sin 5.9 | Se incluyen |
| El Playbook (0.0) no tiene subsecciones | Sus páginas van en la página de la sección, a ancho completo |
| El v6 renombra Pink Social como «Pink digital business», pero 4.3 sigue diciendo «Pink Social para Squirrel Social» | Literal, sin unificar |
| «Versión 1.0.3», anterior a la 1.0.4 del v4 | Se muestra 1.0.3, como dice el PDF |

Erratas que se mantienen: «Introducciónt» (8.1, solo cabecera; no llega a la web), «Idead que complementan» (9.3), «tomanel» (15.0), «Adverstisement» (diagrama de 1.3), «harmonía» (7.1), «(En retrato: de 24 a 35 mm.» sin cerrar (7.1), «Especimen» sin tilde.
