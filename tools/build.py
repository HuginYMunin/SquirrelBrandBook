import html
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import marcado as M
from componentes import Componentes, icono, logo

RAIZ = HERE.parent
CONTENIDO = RAIZ / "contenido"
SRC = RAIZ / "src"
SITE = RAIZ / "site"
TITULO = "Squirrel Brand Guidelines"


def clave(numero):
    return tuple(int(x) for x in numero.split("."))


def slug_de(ruta):
    return re.sub(r"^\d+(-\d+)?-", "", ruta.stem)


def cargar():
    portada, intro = M.leer(CONTENIDO / "_portada.md")
    secciones = []
    for carpeta in sorted(p for p in CONTENIDO.iterdir() if p.is_dir() and re.match(r"^\d+-", p.name)):
        datos, cuerpo = M.leer(carpeta / "_seccion.md")
        sec = dict(datos, cuerpo=cuerpo, slug=datos.get("slug") or slug_de(carpeta), subs=[])
        for ruta in carpeta.glob("*.md"):
            if ruta.name.startswith("_"):
                continue
            d, c = M.leer(ruta)
            sec["subs"].append(dict(d, cuerpo=c, slug=d.get("slug") or slug_de(ruta), archivo=ruta))
        sec["subs"].sort(key=lambda s: clave(s["numero"]))
        secciones.append(sec)
    secciones.sort(key=lambda s: clave(s["numero"]))
    return portada, intro, secciones


def rutas(secciones):
    orden, refs = [], {}
    for sec in secciones:
        sec["ruta"] = f"{sec['slug']}/index.html"
        orden.append(("sec", sec, sec))
        for sub in sec["subs"]:
            sub["ruta"] = f"{sec['slug']}/{sub['slug']}.html"
            refs[sub["numero"]] = sub["ruta"]
            orden.append(("sub", sub, sec))
        refs.setdefault(sec["numero"], sec["ruta"])
    return orden, refs


def pie(portada):
    return (f"<footer class='pie-libro'><span>{TITULO}</span><span>{html.escape(portada.get('version', ''))}</span>"
            f"<span>{html.escape(portada.get('fecha', ''))}</span></footer>")


def indice(raiz, secciones, actual_sec=None, actual_sub=None, portada=None):
    filas = []
    for sec in secciones:
        es_actual = sec is actual_sec
        subs = "".join(
            f"<li><a href='{raiz}{s['ruta']}'{' aria-current=\"page\" class=\"on\"' if s is actual_sub else ''}>"
            f"<span class='num'>{s['numero']}</span><span>{html.escape(s['titulo'])}</span></a></li>" for s in sec["subs"])
        aqui = ' aria-current="page"' if es_actual and actual_sub is None else ""
        boton, lista = "", ""
        if sec["subs"]:
            id_ = "s" + sec["numero"].replace(".", "-")
            boton = (f"<button type='button' class='sec-abrir' aria-expanded='{'true' if es_actual else 'false'}' "
                     f"aria-controls='{id_}' aria-label='Subsecciones de {html.escape(sec['titulo'])}'>{icono('chevron-abajo')}</button>")
            lista = f"<div class='subs' id='{id_}'><ul>{subs}</ul></div>"
        filas.append(f"<li class='sec{' abierta actual' if es_actual else ''}'><div class='sec-fila'>"
                     f"<a href='{raiz}{sec['ruta']}'{aqui}><span class='num'>{sec['numero']}</span><span>{html.escape(sec['titulo'])}</span></a>{boton}</div>{lista}</li>")
    return f"""<header class="barra">
  <a class="marca" href="{raiz}index.html" aria-label="{TITULO}, inicio">{logo()}</a>
  <button type="button" class="menu" aria-expanded="false" aria-controls="lateral">Índice</button>
</header>
<aside class="lateral" id="lateral">
  <a class="marca" href="{raiz}index.html" aria-label="{TITULO}, inicio">{logo()}</a>
  <div class="buscar" role="search">
    <label class="caja-buscar">{icono('buscar')}<span class="sr">Buscar en el manual</span>
      <input type="search" id="q" placeholder="Buscar" autocomplete="off" spellcheck="false" aria-controls="resultados">
      <kbd>/</kbd></label>
  </div>
  <div class="resultados" id="resultados" hidden></div>
  <nav class="indice" aria-label="Índice"><ul>{''.join(filas)}</ul></nav>
  <p class="lateral-pie"><span>{html.escape(portada.get('version', ''))}</span><span>{html.escape(portada.get('fecha', ''))}</span></p>
</aside>"""


def documento(raiz, titulo, cuerpo, ctx_indice, clase="", descripcion=None):
    descripcion = descripcion or f"{TITULO}. Principios de identidad de Squirrel y cómo aplicarlos."
    return f"""<!doctype html>
<html lang="es" data-raiz="{raiz}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titulo)}</title>
<meta name="description" content="{html.escape(descripcion)}">
<meta name="theme-color" content="#111112">
<link rel="icon" href="{raiz}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{raiz}assets/fonts/neuemontreal-medium.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{raiz}assets/app.css">
<script>document.documentElement.classList.add('js')</script>
</head>
<body class="{clase}">
<a class="saltar" href="#main">Saltar al contenido</a>
{ctx_indice}
<main id="main">
{cuerpo}
</main>
<dialog class="visor" aria-label="Figura ampliada"><button type="button" class="visor-cerrar" aria-label="Cerrar">{icono('cerrar')}</button></dialog>
<p class="aviso" role="status" aria-live="polite"></p>
<script src="{raiz}assets/busqueda.js" defer></script>
<script src="{raiz}assets/app.js" defer></script>
</body>
</html>
"""


def paginador(orden, i, raiz):
    def enlace(item, rel, etiqueta, nombre_icono):
        if not item:
            return "<span></span>"
        nodo = item[1]
        flecha = icono(nombre_icono)
        dir_ = f"{flecha}{etiqueta}" if rel == "prev" else f"{etiqueta}{flecha}"
        return (f"<a class='{rel}' rel='{rel}' href='{raiz}{nodo['ruta']}'><span class='dir'>{dir_}</span>"
                f"<span class='a'><span class='num'>{nodo['numero']}</span>{html.escape(nodo['titulo'])}</span></a>")
    anterior = orden[i - 1] if i > 0 else None
    siguiente = orden[i + 1] if i + 1 < len(orden) else None
    return ("<nav class='paginador' aria-label='Anterior y siguiente'>"
            + enlace(anterior, "prev", "Anterior", "flecha-izquierda")
            + enlace(siguiente, "next", "Siguiente", "flecha-derecha") + "</nav>")


def paginas_texto(valor):
    if not valor:
        return ""
    return ("Páginas " if "," in valor or "–" in valor else "Página ") + valor + " del PDF"


def pagina_seccion(i, sec, orden, secciones, portada, refs):
    raiz = "../"
    ctx = Componentes(raiz, refs)
    lista = "".join(f"<li><a href='{raiz}{s['ruta']}'><span class='num'>{s['numero']}</span><span>{html.escape(s['titulo'])}</span></a></li>" for s in sec["subs"])
    extra = M.cuerpo_html(sec["cuerpo"], ctx) if sec["cuerpo"].strip() else ""
    cuerpo = f"""<section class="apertura">
  <div class="apertura-cab"><h1>{html.escape(sec['titulo'])}</h1><p class="apertura-num">{sec['numero']}</p></div>
  {f"<ul class='apertura-lista'>{lista}</ul>" if lista else ""}
  <div class="apertura-pie">{pie(portada)}</div>
</section>
{f"<div class='tras-apertura'>{extra}</div>" if extra else ""}
{paginador(orden, i, raiz)}
"""
    return documento(raiz, f"{sec['numero']} {sec['titulo']} — {TITULO}", cuerpo, indice(raiz, secciones, sec, None, portada), "en-apertura")


def pagina_sub(i, sub, sec, orden, secciones, portada, refs):
    raiz = "../"
    ctx = Componentes(raiz, refs)
    contenido = M.cuerpo_html(sub["cuerpo"], ctx)
    bloques = re.findall(r"^:::\s*\w+(.*)$", sub["cuerpo"], flags=re.M)
    oscura = " hoja-oscura" if bloques and all("oscuro" in b.split() for b in bloques) else ""
    cuerpo = f"""<article class="hoja{oscura}">
  <header class="cab">
    <span class="cab-num">{sub['numero']}</span>
    <h1><a href="{raiz}{sec['ruta']}">{html.escape(sec['titulo'])}</a><span>{html.escape(sub['titulo'])}</span></h1>
  </header>
  {contenido}
</article>
{paginador(orden, i, raiz)}
<div class="final">{pie(portada)}<p class="origen">{paginas_texto(sub.get('paginas', ''))}</p></div>
"""
    return documento(raiz, f"{sub['numero']} {sub['titulo']} — {sec['titulo']} — {TITULO}", cuerpo,
                     indice(raiz, secciones, sec, sub, portada), "en-hoja" + (" oscura" if oscura else ""),
                     f"{sub['numero']} {sub['titulo']}. {sec['titulo']}. {TITULO}.")


def pagina_inicio(portada, intro, secciones, refs):
    raiz = ""
    ctx = Componentes(raiz, refs)
    izq, _, der = intro.partition("+++")
    mitad = (len(secciones) + 1) // 2
    columnas = ""
    for grupo in (secciones[:mitad], secciones[mitad:]):
        filas = ""
        for sec in grupo:
            subs = "".join(f"<li><a href='{s['ruta']}'><span class='num'>{s['numero']}</span>{html.escape(s['titulo'])}</a></li>" for s in sec["subs"])
            filas += (f"<li class='mapa-sec'><a class='mapa-titulo' href='{sec['ruta']}'><span class='num'>{sec['numero']}</span>{html.escape(sec['titulo'])}</a>"
                      + (f"<ul>{subs}</ul>" if subs else "") + "</li>")
        columnas += f"<ul class='mapa-col'>{filas}</ul>"
    cuerpo = f"""<section class="portada" aria-label="Portada">
  <img class="portada-foto" src="assets/img/portada.webp" alt="" fetchpriority="high">
  <div class="kv" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
  <h1 class="portada-titulo">{html.escape(portada.get('titulo', 'Squirrel'))} <span>{html.escape(portada.get('subtitulo', 'Brand Guidelines'))}</span></h1>
  <div class="portada-pie">{pie(portada)}</div>
</section>
<section class="inicio-bloque" aria-labelledby="h-intro">
  <p class="inicio-rotulo" id="h-intro">Introducción</p>
  <div class="intro"><div>{M.piezas(izq.split(chr(10)), ctx)}</div><div>{M.piezas(der.split(chr(10)), ctx)}</div></div>
</section>
<section class="inicio-bloque" aria-labelledby="h-indice">
  <p class="inicio-rotulo" id="h-indice">Índice</p>
  <div class="mapa">{columnas}</div>
  {pie(portada)}
</section>
<section class="contra" aria-label="Contraportada">{logo()}</section>
"""
    return documento(raiz, TITULO, cuerpo, indice(raiz, secciones, portada=portada), "en-apertura inicio")


def favicon():
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#111112"/>'
            '<g fill="#fff"><rect x="12" y="12" width="10" height="10"/><rect x="42" y="12" width="10" height="10"/>'
            '<rect x="12" y="42" width="10" height="10"/><rect x="42" y="42" width="10" height="10"/></g></svg>')


def copiar_recursos():
    if SITE.exists():
        shutil.rmtree(SITE)
    destino = SITE / "assets"
    destino.mkdir(parents=True)
    for origen, nombre in (("fonts", "fonts"), ("img", "img"), ("svg", "svg"), ("iconos", "iconos")):
        if (SRC / origen).exists():
            shutil.copytree(SRC / origen, destino / nombre, ignore=shutil.ignore_patterns("*.json"))
    css = "\n".join(p.read_text(encoding="utf-8") for p in sorted((SRC / "css").glob("*.css")))
    (destino / "app.css").write_text(css, encoding="utf-8")
    shutil.copy(SRC / "js" / "app.js", destino / "app.js")
    (destino / "favicon.svg").write_text(favicon(), encoding="utf-8")


def main():
    portada, intro, secciones = cargar()
    orden, refs = rutas(secciones)
    copiar_recursos()
    (SITE / "index.html").write_text(pagina_inicio(portada, intro, secciones, refs), encoding="utf-8")
    busqueda = []
    for i, (tipo, nodo, sec) in enumerate(orden):
        destino = SITE / nodo["ruta"]
        destino.parent.mkdir(parents=True, exist_ok=True)
        if tipo == "sec":
            destino.write_text(pagina_seccion(i, nodo, orden, secciones, portada, refs), encoding="utf-8")
            texto = " ".join(s["titulo"] for s in nodo["subs"]) + " " + M.texto_plano(nodo["cuerpo"])
            busqueda.append(dict(n=nodo["numero"], t=nodo["titulo"], s="", u=nodo["ruta"], x=texto.strip()))
        else:
            destino.write_text(pagina_sub(i, nodo, sec, orden, secciones, portada, refs), encoding="utf-8")
            busqueda.append(dict(n=nodo["numero"], t=nodo["titulo"], s=sec["titulo"], u=nodo["ruta"], x=M.texto_plano(nodo["cuerpo"])))
    (SITE / "assets" / "busqueda.js").write_text(
        "window.INDICE_BUSQUEDA=" + json.dumps(busqueda, ensure_ascii=False, separators=(",", ":")) + ";", encoding="utf-8")
    print(f"{len(orden) + 1} páginas · {len(secciones)} secciones · {sum(len(s['subs']) for s in secciones)} subsecciones")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
