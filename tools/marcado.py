import html
import re
import unicodedata

BLOQUES = {"pliego", "texto", "lamina", "descargas"}


def leer(ruta):
    texto = ruta.read_text(encoding="utf-8").replace("\r\n", "\n")
    datos, cuerpo = {}, texto
    if texto.startswith("---\n"):
        fin = texto.find("\n---", 4)
        for linea in texto[4:fin].splitlines():
            if ":" in linea:
                k, v = linea.split(":", 1)
                datos[k.strip()] = v.strip()
        cuerpo = texto[fin + 4:].lstrip("\n")
    return datos, cuerpo


def en_linea(texto, ctx):
    t = html.escape(texto, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)

    def interno(m):
        destino = ctx.ref(m.group(2), m.group(3) or "")
        return f"<a class='ref' href='{destino}'>{m.group(1)}</a>"

    t = re.sub(r"\[\[([^|\]]+)\|([\d.]+)(#[\w-]+)?\]\]", interno, t)

    def externo(m):
        url = html.unescape(m.group(2))
        if re.match(r"^[a-z]+:", url):
            return f"<a class='ref' href='{html.escape(url)}' target='_blank' rel='noopener'>{m.group(1)}</a>"
        return f"<a class='ref' href='{ctx.raiz}{html.escape(url)}'>{m.group(1)}</a>"

    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", externo, t)


def grupos(lineas):
    actual = []
    for linea in lineas:
        if not linea.strip():
            if actual:
                yield actual
                actual = []
        else:
            actual.append(linea.rstrip())
    if actual:
        yield actual


def piezas(lineas, ctx):
    salida = []
    for g in grupos(lineas):
        i = 0
        while i < len(g):
            linea = g[i]
            if linea.startswith("@"):
                nombre, _, args = linea[1:].partition(" ")
                lote = [args]
                while i + 1 < len(g) and g[i + 1].startswith("@" + nombre + " ") and nombre in ctx.agrupables:
                    i += 1
                    lote.append(g[i][len(nombre) + 2:])
                salida.append(ctx.componente(nombre, lote))
            elif linea.startswith("<"):
                salida.append(linea)
            elif linea.startswith("#### "):
                salida.append(f"<p class='titular gris'>{en_linea(linea[5:], ctx)}</p>")
            elif linea.startswith("### "):
                salida.append(f"<p class='titular'>{en_linea(linea[4:], ctx)}</p>")
            elif linea.startswith("## "):
                salida.append(f"<h3 class='label'>{en_linea(linea[3:], ctx)}</h3>")
            elif linea.startswith("# "):
                salida.append(f"<p class='display'>{en_linea(linea[2:], ctx)}</p>")
            elif linea.startswith("> "):
                texto = [linea[2:]]
                while i + 1 < len(g) and g[i + 1].startswith("> "):
                    i += 1
                    texto.append(g[i][2:])
                salida.append(f"<aside class='nota'><p>{en_linea(' '.join(texto), ctx)}</p></aside>")
            elif linea.startswith("- "):
                items = [linea[2:]]
                while i + 1 < len(g) and (g[i + 1].startswith("- ") or g[i + 1].startswith("  ")):
                    i += 1
                    if g[i].startswith("- "):
                        items.append(g[i][2:])
                    else:
                        items[-1] += " " + g[i].strip()
                salida.append("<ul class='lista'>" + "".join(f"<li>{en_linea(x, ctx)}</li>" for x in items) + "</ul>")
            else:
                texto = [linea[1:] if linea.startswith("\\") else linea]
                while i + 1 < len(g) and not re.match(r"^(@|<|#|> |- )", g[i + 1]):
                    i += 1
                    texto.append(g[i][1:] if g[i].startswith("\\") else g[i])
                salida.append(f"<p>{en_linea(' '.join(texto), ctx)}</p>")
            i += 1
    return "".join(salida)


def ancla(texto):
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-") or "apartado"


def cuerpo_html(cuerpo, ctx):
    lineas = cuerpo.split("\n")
    salida, suelto, i = [], [], 0
    usadas = set()

    def soltar():
        if any(x.strip() for x in suelto):
            salida.append(f"<section class='pliego texto'><div class='copia'>{piezas(suelto, ctx)}</div></section>")
        suelto.clear()

    while i < len(lineas):
        linea = lineas[i]
        m = re.match(r"^:::\s*(\w+)\s*(.*)$", linea)
        if m and m.group(1) in BLOQUES:
            soltar()
            tipo, clases = m.group(1), m.group(2).split()
            dentro = []
            i += 1
            while i < len(lineas) and lineas[i].strip() != ":::":
                dentro.append(lineas[i])
                i += 1
            if "+++" in [x.strip() for x in dentro]:
                corte = [x.strip() for x in dentro].index("+++")
                copia, plancha = dentro[:corte], dentro[corte + 1:]
            elif tipo == "lamina":
                copia, plancha = [], dentro
            else:
                copia, plancha = dentro, []
            cls = " ".join([tipo] + clases)
            partes = ""
            if any(x.strip() for x in copia):
                partes += f"<div class='copia'>{piezas(copia, ctx)}</div>"
            if any(x.strip() for x in plancha):
                partes += f"<div class='plancha'>{piezas(plancha, ctx)}</div>"
            salida.append(f"<section class='pliego {cls}'>{partes}</section>")
        elif linea.startswith("# "):
            soltar()
            titulo = linea[2:].strip()
            base = ancla(titulo)
            id_ = base
            n = 2
            while id_ in usadas:
                id_ = f"{base}-{n}"
                n += 1
            usadas.add(id_)
            salida.append(f"<h2 class='apartado' id='{id_}'><a href='#{id_}'>{en_linea(titulo, ctx)}</a></h2>")
        else:
            suelto.append(linea)
        i += 1
    soltar()
    return "".join(salida)


def texto_plano(cuerpo):
    t = re.sub(r"\[\[([^|\]]+)\|[^\]]+\]\]", r"\1", cuerpo)
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
    t = re.sub(r"^@figura [^|\n]*\|?", "", t, flags=re.M)
    t = re.sub(r"^@\S+.*$", "", t, flags=re.M)
    t = re.sub(r"^(:::.*|\+\+\+|#+ |> |- )", "", t, flags=re.M)
    t = t.replace("**", "").replace("\\", "")
    return re.sub(r"\s+", " ", t).strip()
