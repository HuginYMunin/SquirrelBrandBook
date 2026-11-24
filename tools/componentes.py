import html
import re
import tomllib
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
SRC = RAIZ / "src"
DATOS = RAIZ / "contenido" / "datos"

PASOS = ["900", "800", "700", "600", "500", "400", "300", "200", "100", "50"]

NOMBRES_ICONOS = {
    "usuario": "Usuario", "buscar": "Buscar", "correo": "Correo", "ajustes": "Ajustes", "reloj": "Reloj",
    "mas": "Más", "globo": "Globo", "documento": "Documento", "calendario": "Calendario",
    "calendario-mas": "Añadir fecha", "cerrar": "Cerrar", "menos": "Menos", "flecha-derecha": "Derecha",
    "flecha-izquierda": "Izquierda", "flecha-arriba": "Arriba", "flecha-abajo": "Abajo",
    "flecha-diagonal": "Diagonal", "girar": "Girar", "chevron-derecha": "Chevron derecha",
    "chevron-izquierda": "Chevron izquierda", "chevron-arriba": "Chevron arriba",
    "chevron-abajo": "Chevron abajo", "descargar": "Descargar", "check": "Check",
}


def icono(nombre, clase="icon"):
    ruta = SRC / "iconos" / f"{nombre}.svg"
    if not ruta.exists():
        return ""
    svg = ruta.read_text(encoding="utf-8").replace("#111112", "currentColor")
    svg = re.sub(r'width="\d+" height="\d+"', 'width="1em" height="1em"', svg, count=1)
    return svg.replace("<svg ", f'<svg class="{clase}" aria-hidden="true" focusable="false" ', 1)


def logo(nombre="logo", etiqueta="squirrel", clase="logo"):
    ruta = SRC / "svg" / f"{nombre}.svg"
    svg = ruta.read_text(encoding="utf-8").replace("#111112", "currentColor")
    return svg.replace("<svg ", f'<svg class="{clase}" role="img" aria-label="{etiqueta}" ', 1)


def medidas(ruta):
    if ruta.suffix == ".svg":
        m = re.search(r'viewBox="[\d.\-]+ [\d.\-]+ ([\d.]+) ([\d.]+)"', ruta.read_text(encoding="utf-8")[:600])
        return (round(float(m.group(1))), round(float(m.group(2)))) if m else (1200, 800)
    with Image.open(ruta) as img:
        return img.size


def luminancia(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def tinta(h):
    lum = luminancia(h)
    return "#111112" if (lum + 0.05) / 0.0556 >= 1.05 / (lum + 0.05) else "#FFFFFF"


class Componentes:
    agrupables = {"descarga"}

    def __init__(self, raiz, refs):
        self.raiz = raiz
        self.refs = refs
        self._colores = None

    def ref(self, numero, ancla=""):
        if numero not in self.refs:
            raise KeyError(f"No existe la subsección {numero} para [[...|{numero}]]")
        return self.raiz + self.refs[numero] + ancla

    @property
    def colores(self):
        if self._colores is None:
            self._colores = tomllib.loads((DATOS / "colores.toml").read_text(encoding="utf-8"))
        return self._colores

    def color(self, clave):
        for grupo in ("base", "acentos", "terciarios"):
            for c in self.colores.get(grupo, []):
                if c["clave"] == clave:
                    return c
        raise KeyError(f"No hay color «{clave}» en contenido/datos/colores.toml")

    def componente(self, nombre, lote):
        funcion = getattr(self, "c_" + nombre.replace("-", "_"), None)
        if funcion is None:
            raise KeyError(f"Componente desconocido: @{nombre}")
        if nombre in self.agrupables:
            return funcion(lote)
        return "".join(funcion(args.strip()) for args in lote)

    def c_figura(self, args):
        partes = [p.strip() for p in args.split("|")]
        archivo, alt = partes[0], partes[1] if len(partes) > 1 else ""
        pie = partes[2] if len(partes) > 2 else ""
        ruta = SRC / "img" / archivo
        if not ruta.exists():
            raise FileNotFoundError(f"Falta la imagen src/img/{archivo}")
        w, h = medidas(ruta)
        src = f"{self.raiz}assets/img/{archivo}"
        alt = html.escape(alt, quote=True)
        leyenda = f"<figcaption>{html.escape(pie)}</figcaption>" if pie else ""
        return (f"<figure class='fig'><a class='zoom' href='{src}' aria-label='Ampliar figura'>"
                f"<img src='{src}' width='{w}' height='{h}' alt='{alt}' loading='lazy' decoding='async'></a>{leyenda}</figure>")

    def c_logo(self, args):
        nombre = args or "logo"
        return f"<div class='panel panel-logo'>{logo(nombre, 'squirrel')}</div>"

    def c_descarga(self, lote):
        items = []
        for linea in lote:
            etiqueta, _, url = [x.strip() for x in linea.partition("|")]
            externo = bool(re.match(r"^[a-z]+:", url))
            href = html.escape(url if externo else self.raiz + url)
            extra = " target='_blank' rel='noopener'" if externo else " download"
            items.append(f"<li><a class='boton' href='{href}'{extra}><span>{html.escape(etiqueta)}</span>{icono('flecha-abajo')}</a></li>")
        return "<ul class='botones'>" + "".join(items) + "</ul>"

    def bloque(self, c, alto=""):
        h = "#" + c["hex"]
        return (f"<button type='button' class='bloque {alto}' data-copy='{h}' style='background:{h};color:{tinta(h)}' "
                f"aria-label='Copiar {h}'>{html.escape(c['nombre'])}</button>")

    def c_colores(self, args):
        base = {c["clave"]: c for c in self.colores["base"]}
        fila_base = (self.bloque(base["cold-black"], "alto") + self.bloque(base["absolute-white"], "alto borde")
                     + "<div class='pila'>" + self.bloque(base["grey"]) + self.bloque(base["neutral"]) + "</div>")
        acentos = "".join(self.bloque(c, "alto") for c in self.colores["acentos"])
        terciarios = "".join(self.bloque(c, "alto") for c in self.colores["terciarios"])
        return (f"<div class='colores'><div class='fila f-base'>{fila_base}</div>"
                f"<div class='fila f-cinco'>{acentos}</div><div class='fila f-cinco'>{terciarios}</div></div>")

    def ficha(self, c, extra=""):
        h = "#" + c["hex"]
        datos = [("RGB", c.get("rgb", "")), ("CMYK", c.get("cmyk", "")), ("Pantone", c.get("pantone", ""))]
        dl = "".join(f"<div><dt>{k}</dt><dd>{html.escape(v) if v else '—'}</dd></div>" for k, v in datos if k != "Pantone" or v or extra != "sin-pantone")
        return (f"<div class='ficha' id='{c['clave']}' style='background:{h};color:{tinta(h)}'>"
                f"<span class='nombre'>{html.escape(c['nombre'])}</span>"
                f"<button type='button' class='hex' data-copy='{h}' aria-label='Copiar {h}'>{h}</button>"
                f"<dl>{dl}</dl></div>")

    def rampa(self, hexes):
        return "<div class='rampa'>" + "".join(
            f"<button type='button' class='muestra' data-copy='#{x}' style='background:#{x};color:{tinta(x)}' aria-label='Copiar #{x}'>#{x}</button>"
            for x in hexes) + "</div>"

    def c_paleta_base(self, args):
        base = {c["clave"]: c for c in self.colores["base"]}
        return ("<div class='paleta'>" + self.ficha(base["cold-black"]) + self.ficha(base["absolute-white"])
                + self.ficha(base["grey"]) + self.rampa(self.colores["grises"])
                + self.ficha(base["neutral"]) + self.rampa(self.colores["neutros"]) + "</div>")

    def c_acentos(self, args):
        return "<div class='paleta'>" + "".join(self.ficha(c) for c in self.colores["acentos"]) + "</div>"

    def c_terciarios(self, args):
        return "<div class='paleta'>" + "".join(self.ficha(c) for c in self.colores["terciarios"]) + "</div>"

    def proporcion(self, partes):
        celdas = ""
        for flex, etiqueta, fondo in partes:
            if fondo == "mixto":
                celdas += (f"<div class='prop mixto' style='flex:{flex}'><i style='background:#EAEAEB'></i>"
                           f"<i style='background:#D7CDC7'></i><span>{etiqueta}</span></div>")
            else:
                borde = " borde" if fondo.upper() == "#FFFFFF" else ""
                celdas += f"<div class='prop{borde}' style='flex:{flex};background:{fondo};color:{tinta(fondo)}'><span>{etiqueta}</span></div>"
        return f"<div class='proporcion'>{celdas}</div>"

    def c_proporcion(self, args):
        if args in ("", "base"):
            return self.proporcion([(60, "60%", "#FFFFFF"), (30, "30%", "#111112"), (10, "10%", "mixto")])
        c = self.color(args)
        return self.proporcion([(40, "40%", "#FFFFFF"), (30, "30%", "#111112"), (10, "10%", "mixto"), (20, "20%", "#" + c["hex"])])

    def c_matices(self, args):
        c = self.color(args)
        escala = c.get("escala", [])
        aa = set(c.get("aa", []))
        marca = c.get("marca", 4)
        pasos = ""
        for i, (paso, x) in enumerate(zip(PASOS, escala)):
            es_marca = i == marca
            pasos += (f"<button type='button' class='paso{' es-marca' if es_marca else ''}' data-copy='#{x}' "
                      f"style='background:#{x};color:{tinta(x)}' aria-label='Copiar #{x}, {paso}'>"
                      + ("<span class='brand'>Brand</span>" if es_marca else "")
                      + f"<span class='n'>{paso}</span>" + ("<span class='aa'>Aa</span>" if i in aa else "")
                      + f"<span class='h'>#{x}</span></button>")
        return (f"<div class='matices' id='matices-{c['clave']}'><p class='rotulo'>Matices de color</p><div class='escala'>{pasos}</div>"
                f"<p class='rotulo'>Proporción en uso de color</p>{self.c_proporcion(args)}</div>")

    def c_especimen(self, args):
        return ("<div class='especimen'><p class='aabb'>Aa<br>Bb</p><p class='glifos'>AaBbCcDdEeFf<br>GgHhIiJjKkLlMm<br>"
                "NnÑñOoPpQqRr<br>SsTtUuVvWwXx<br>YyZz<br><br>0123456789<br>()[]{}¡!@#$%&amp;<br>=¿?*+-/</p></div>")

    def c_iconos(self, args):
        celdas = "".join(
            f"<a class='icono-lib' href='{self.raiz}assets/iconos/{k}.svg' download title='Descargar {v} en SVG'>{icono(k)}<span>{v}</span></a>"
            for k, v in NOMBRES_ICONOS.items() if (SRC / "iconos" / f"{k}.svg").exists())
        return f"<div class='panel libreria'>{celdas}</div>"
