import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

import pymupdf
from PIL import Image, ImageChops, ImageDraw

RAIZ = Path(__file__).resolve().parent.parent
PDF = RAIZ / "fuente" / "squirrel_brandbook.pdf"
CONTENIDO = RAIZ / "contenido"
IMG = RAIZ / "src" / "img"
SVG = RAIZ / "src" / "svg"
ICONOS = RAIZ / "src" / "iconos"
PAGINA = (0, 0, 1920, 1080)

SECCIONES = [
    ("0.0", "Playbook", [], list(range(5, 29))),
    ("1.0", "Marca y arquitectura", [
        ("1.1", "Una identidad que conecta", [30]),
        ("1.2", "Arquitectura", [31]),
        ("1.3", "El ecosistema Squirrel", [32, 33]),
        ("1.4", "Los niveles del sistema", [34]),
    ], []),
    ("2.0", "Logotipo", [
        ("2.1", "Logotipo", [36, 37]),
        ("2.2", "Construcción", [38]),
        ("2.3", "Área de seguridad y tamaño mínimo", [39]),
        ("2.4", "Versión positiva y negativa", [40]),
        ("2.5", "Sobre fotografía", [41]),
        ("2.6", "Colocación dentro del marco", [42]),
        ("2.7", "El logotipo en iconos y perfiles", [43]),
        ("2.8", "Usos incorrectos", [44]),
        ("2.9", "Descargas", [45]),
    ], []),
    ("3.0", "Sistema de marca", [
        ("3.1", "Introducción", [47]),
        ("3.2", "Logotipo de Business Unit", [48, 55]),
        ("3.3", "Composición", [49]),
        ("3.4", "Área de seguridad y tamaño mínimo", [50]),
        ("3.5", "Versión positiva y negativa", [51]),
        ("3.6", "Sobre fotografía", [52]),
        ("3.7", "Endosados supeditados", [53, 54]),
        ("3.8", "Endosados de autoría", [56]),
        ("3.9", "Endosados colaborativos", [57]),
        ("3.10", "Descargas", [58]),
    ], []),
    ("4.0", "Color", [
        ("4.1", "Introducción", [60]),
        ("4.2", "Paleta base", [61, 62]),
        ("4.3", "Sistema de acentos", [63, 64, 65, 66, 67, 68]),
        ("4.4", "Colores terciarios", [69, 70, 71, 72]),
        ("4.5", "Descargas", [73]),
    ], []),
    ("5.0", "Tipografía", [
        ("5.1", "Introducción", [75]),
        ("5.2", "Familia", [76]),
        ("5.3", "Espécimen", [77]),
        ("5.4", "Interlineado", [78]),
        ("5.5", "Escala", [79]),
        ("5.6", "Tipografía Dont’s", [80]),
        ("5.7", "Composición", [81]),
        ("5.8", "Uso del color", [82]),
        ("5.9", "Descargas", [83]),
    ], []),
    ("6.0", "Iconografía", [
        ("6.1", "Retícula base", [85, 86]),
        ("6.2", "Alineación", [87]),
        ("6.3", "Escala", [88]),
        ("6.4", "Librería", [89]),
        ("6.5", "Descargas", [90]),
    ], []),
    ("7.0", "Fotografía", [
        ("7.1", "Concepto", [92]),
        ("7.2", "Técnica", [93, 94, 95, 96]),
        ("7.3", "Registros", [97, 98, 99]),
        ("7.4", "Verticales", [100, 101]),
        ("7.5", "Qué no", [102, 103]),
        ("7.6", "Descargas", [104]),
    ], []),
    ("8.0", "Sistema gráfico y Key visual", [
        ("8.1", "Sistema gráfico", [106, 107, 108]),
        ("8.2", "Key Visual", [109, 110, 111]),
        ("8.3", "Retícula", [112, 113, 114, 115, 116]),
        ("8.4", "Aplicación", [117, 118, 119, 120, 121, 122, 123]),
        ("8.5", "Descargas", [124]),
    ], []),
    ("9.0", "Tono de voz", [
        ("9.1", "Voz y personalidad", [126]),
        ("9.2", "Principios de tono", [127, 128]),
        ("9.3", "Complemento", [129, 130]),
        ("9.4", "Palabras que usamos y que evitamos", [131]),
        ("9.5", "Voz por canal", [132]),
        ("9.6", "Construir un mensaje", [133]),
    ], []),
    ("10.0", "Audiovisual", [
        ("10.1", "Introducción", [135]),
        ("10.2", "Principios", [136]),
        ("10.3", "Video", [137]),
        ("10.4", "Motion", [138, 139, 140]),
        ("10.5", "Logotipo en movimiento", [141]),
        ("10.6", "Formatos", [142]),
        ("10.7", "Especificaciones y normas", [143]),
    ], []),
    ("11.0", "Digital", [
        ("11.1", "UI Kit básico", [145, 146, 147, 148, 149]),
        ("11.2", "Redes sociales", [150]),
        ("11.3", "Email", [151]),
        ("11.4", "Firma Email", [152]),
        ("11.5", "Fondos Teams", [153, 154]),
        ("11.6", "Descargas", [155]),
    ], []),
    ("12.0", "Ilustración", [
        ("12.1", "Concepto", [157]),
        ("12.2", "Colección", [158]),
        ("12.3", "Tratamiento visual", [159]),
        ("12.4", "Composición", [160]),
        ("12.5", "Normas de uso", [161]),
    ], []),
    ("13.0", "Presentaciones y plantillas", [
        ("13.1", "PPT", [163]),
        ("13.2", "Word", [164]),
        ("13.3", "Descargas", [165]),
    ], []),
    ("14.0", "Papelería", [
        ("14.1", "Tarjetas de visita", [167]),
        ("14.2", "Tarjetas de visita. Verticales", [168]),
        ("14.3", "A4. Papel membrete", [169]),
        ("14.4", "Sobre", [170]),
        ("14.5", "Carpeta", [171]),
        ("14.6", "Descargas", [172]),
    ], []),
    ("15.0", "Eventos y ferias", [
        ("15.1", "Eventos y ferias", [174, 175]),
    ], []),
    ("16.0", "Merchandising", [
        ("16.1", "Pautas", [177]),
        ("16.2", "Ejemplos", [178, 179]),
    ], []),
    ("17.0", "Uniformes", [
        ("17.1", "Pautas", [181]),
        ("17.2", "Ejemplos", [182]),
    ], []),
    ("18.0", "Espacios", [
        ("18.1", "Indoor", [184]),
        ("18.2", "Outdoor", [185]),
        ("18.3", "Facilities", [186, 187]),
    ], []),
]

PLANCHAS = {
    36: "@logo logo\n@descarga Logotipo SVG | assets/svg/logo.svg\n@descarga Logotipo blanco SVG | assets/svg/logo-blanco.svg",
    60: "@colores",
    61: "@paleta-base",
    62: "@proporcion base",
    63: "@acentos",
    64: "@matices",
    65: "@matices",
    66: "@matices",
    67: "@matices",
    68: "@matices",
    69: "@terciarios",
    70: "@matices",
    71: "@matices",
    72: "@matices",
    77: "@especimen",
    89: "@iconos",
}

LOGOS = {"logo": 36, "logo-network": 48}

SOLO_PLANCHA = {77, 122, 123}

NO_NOMBRES = {"Brand", "Aa", "RGB", "CMYK", "Pantone", "Matices de color", "Proporción en uso de color"}

DESCARGAS = {45, 58, 73, 83, 90, 104, 124, 155, 165, 172}


def pagina_de(componente):
    return next(n for n, v in PLANCHAS.items() if v.split()[0] == componente)


def slug(texto):
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def luminancia(color):
    r, g, b = ((color >> 16) & 255) / 255, ((color >> 8) & 255) / 255, (color & 255) / 255
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def es_gris(color):
    r, g, b = (color >> 16) & 255, (color >> 8) & 255, color & 255
    return 100 <= r <= 200 and abs(r - g) < 20 and abs(g - b) < 20


def fondo(pagina):
    for dr in pagina.get_drawings()[:4]:
        r = dr["rect"]
        if r.width > 1800 and r.height > 1000 and dr.get("fill") is not None:
            return dr["fill"]
    return (1, 1, 1)


def es_oscuro(pagina):
    f = fondo(pagina)
    return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2] < 0.25


def lineas(pagina):
    f = fondo(pagina)
    color_fondo = (round(f[0] * 255) << 16) | (round(f[1] * 255) << 8) | round(f[2] * 255)
    salida = []
    for nb, bloque in enumerate(pagina.get_text("dict")["blocks"]):
        suelta = None
        for linea in bloque.get("lines", []):
            spans = [s for s in linea["spans"] if s["text"].strip()]
            if not spans:
                continue
            bala = None
            if spans[0]["text"].strip() in ("•", "■", "▪"):
                bala = spans[0]["color"] != color_fondo
                spans = spans[1:]
            if not spans:
                suelta = (bala, linea["bbox"][1])
                continue
            if bala is None and suelta and abs(spans[0]["bbox"][1] - suelta[1]) < 4:
                bala = suelta[0]
            suelta = None
            caja = pymupdf.Rect(spans[0]["bbox"])
            for sp in spans[1:]:
                caja |= pymupdf.Rect(sp["bbox"])
            texto = ""
            for sp in spans:
                t = sp["text"]
                if sp["flags"] & 16 and t.strip():
                    t = re.sub(r"^(\s*)(.*?)(\s*)$", r"\1**\2**\3", t)
                texto += t
            texto = re.sub(r"\s+", " ", texto.replace("****", "")).strip()
            texto = re.sub(r"^(\d+\.)(?=[^\s\d])", r"\1 ", texto)
            if bala:
                texto = "• " + texto
            salida.append(dict(caja=caja, texto=texto, bloque=nb,
                               plano=re.sub(r"\s+", " ", "".join(sp["text"] for sp in spans)).strip(),
                               tam=spans[0]["size"], color=spans[0]["color"]))
    return salida


def graficos(pagina):
    rects = []
    for dr in pagina.get_drawings():
        r = dr["rect"] & pymupdf.Rect(PAGINA)
        if r.is_empty or (r.width > 1800 and r.height > 1000):
            continue
        if r.y1 < 90 or r.y0 > 1015:
            continue
        rects.append(r)
    return rects


def caja_nota(r):
    return r.x1 < 460 and r.y0 > 800 and r.y1 < 960


def clasificar(pagina):
    ls = lineas(pagina)
    gr = graficos(pagina)
    solidos = [r for r in gr if min(r.width, r.height) >= 3 and not caja_nota(r)]
    cabecera, nota, copia, figura = [], [], [], []
    for l in ls:
        c = l["caja"]
        if (c.y0 < 85 and c.x0 < 600 and l["tam"] <= 24) or (c.y0 > 1020 and l["tam"] <= 16):
            cabecera.append(l)
        elif l["tam"] < 15.5 and caja_nota(c):
            nota.append(l)
        elif c.x0 < 420 and c.x1 < 960 and not any(c.intersects(r) for r in solidos):
            copia.append(l)
        else:
            figura.append(l)
    return cabecera, nota, copia, figura, [r for r in gr if not caja_nota(r)]


def parrafos(copia):
    copia = sorted(copia, key=lambda l: (round(l["caja"].y0), l["caja"].x0))
    bloques = []
    anterior = None
    x_lista = None
    for l in copia:
        texto = l["texto"]
        bala = texto[:1] in "•■▪"
        if bala:
            texto = texto[1:].strip()
        num = re.match(r"\d+\. ", texto) is not None
        gris = es_gris(l["color"])
        nuevo = True
        if anterior is not None and not bala and not num:
            salto = l["caja"].y0 - anterior["caja"].y0
            mismo = gris == anterior["gris"] and abs(l["tam"] - anterior["tam"]) < 1
            cerca = salto <= l["tam"] * 1.45
            if mismo and cerca and abs(l["caja"].x0 - anterior["x"]) < 40:
                nuevo = False
            elif anterior["bala"] and cerca and abs(l["tam"] - anterior["tam"]) < 3:
                nuevo = False
        if nuevo:
            if not num:
                x_lista = None
            elif x_lista is None:
                x_lista = l["caja"].x0
            nivel = 1 if num and l["caja"].x0 - x_lista > 15 else 0
            bloques.append(dict(texto=texto, gris=gris, tam=l["tam"], bala=bala, num=num, nivel=nivel, y=l["caja"].y0))
            anterior = dict(caja=l["caja"], gris=gris, tam=l["tam"], x=l["caja"].x0, bala=bala, x0b=l["caja"].x0)
        else:
            previo = bloques[-1]["texto"]
            if re.search(r"[a-záéíóúñ]-$", previo) and texto[:1].islower():
                bloques[-1]["texto"] = previo[:-1] + texto
            else:
                bloques[-1]["texto"] = previo + " " + texto
            anterior["caja"] = l["caja"]
    return bloques


def escapar(texto):
    if re.match(r"^(#|-|>|@|:::|\+\+\+|<|\\|\||\d+\. )", texto):
        return "\\" + texto
    return texto


def tabla(copia, nota):
    filas = {}
    for l in copia:
        filas.setdefault(round(l["caja"].y0 / 4), []).append(l)
    filas = sorted((sorted(f, key=lambda l: l["caja"].x0) for f in filas.values() if len({round(l["caja"].x0 / 40) for l in f}) > 1),
                   key=lambda f: f[0]["caja"].y0)
    if not filas:
        return copia, nota, None
    columnas = [l["caja"].x0 for l in filas[0]]
    arriba = filas[0][0]["caja"].y0
    usadas = {id(l) for f in filas for l in f}
    cabecera = [l for l in copia + nota if id(l) not in usadas and 0 < arriba - l["caja"].y0 < 70
                and any(abs(l["caja"].x0 - x) < 4 for x in columnas)]
    usadas |= {id(l) for l in cabecera}
    celdas = [" ".join(l["plano"] for l in cabecera if abs(l["caja"].x0 - x) < 4) for x in columnas]
    md = "| " + " | ".join(celdas) + " |\n|" + "---|" * len(columnas)
    md += "".join("\n| " + " | ".join(l["plano"] for l in f) + " |" for f in filas)
    return [l for l in copia if id(l) not in usadas], [l for l in nota if id(l) not in usadas], (arriba, md)


def markdown_copia(copia, tab=None):
    salida = []
    for b in parrafos(copia):
        if tab and b["y"] > tab[0]:
            salida.append(tab[1])
            tab = None
        t = re.sub(r"\s+", " ", b["texto"]).strip()
        if b["bala"]:
            salida.append("- " + t)
        elif b["num"]:
            salida.append("   " * b["nivel"] + t)
        elif b["tam"] >= 150:
            salida.append("# " + t)
        elif b["tam"] >= 48:
            salida.append(("#### " if b["gris"] else "### ") + t)
        elif b["gris"]:
            salida.append("## " + t)
        else:
            salida.append(escapar(t))
    if tab:
        salida.append(tab[1])
    texto = ""
    for i, linea in enumerate(salida):
        lista = re.match(r"- |\s*\d+\. ", linea) and re.match(r"- |\s*\d+\. ", salida[i - 1])
        if i and not lista:
            texto += "\n"
        texto += linea + "\n"
    return texto.strip()


def grande(copia):
    total = sum(len(l["plano"]) for l in copia) or 1
    return sum(len(l["plano"]) for l in copia if l["tam"] >= 23.5) / total > 0.5


def texto_figura(figura):
    figura = sorted(figura, key=lambda l: (l["bloque"], l["caja"].y0, l["caja"].x0))
    t = " ".join(l["plano"] for l in figura)
    t = re.sub(r"\s+", " ", t).replace("|", "/").strip()
    return t


def region(limpio, n, copia, nota, cabecera):
    pagina = limpio[n - 1]
    k = 0.25
    pix = pagina.get_pixmap(matrix=pymupdf.Matrix(k, k), alpha=False)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    lisa = Image.new("RGB", img.size, tuple(round(v * 255) for v in fondo(pagina)))
    dif = ImageChops.difference(img, lisa).convert("L").point(lambda v: 255 if v > 3 else 0)
    tapa = Image.new("L", img.size, 0)
    pincel = ImageDraw.Draw(tapa)
    for l in copia + nota + cabecera:
        c = l["caja"]
        pincel.rectangle(((c.x0 - 8) * k, (c.y0 - 4) * k, (c.x1 + 8) * k, (c.y1 + 4) * k), fill=255)
    if nota:
        pincel.rectangle((0, 820 * k, 460 * k, 960 * k), fill=255)
    caja = ImageChops.subtract(dif, tapa).getbbox()
    if not caja:
        return None
    u = pymupdf.Rect(caja[0] / k, caja[1] / k, caja[2] / k, caja[3] / k) & pymupdf.Rect(PAGINA)
    if u.width < 40 or u.height < 40:
        return None
    return u


def pulir_region(r):
    for ancla in (0, 36, 501, 656, 966):
        if 0 <= r.x0 - ancla < 14:
            r.x0 = ancla
    for ancla in (1884, 1920):
        if 0 <= ancla - r.x1 < 14:
            r.x1 = ancla
    for ancla in (0, 36, 206):
        if 0 <= r.y0 - ancla < 14:
            r.y0 = ancla
    for ancla in (1044, 1080):
        if 0 <= ancla - r.y1 < 14:
            r.y1 = ancla
    return pymupdf.Rect(round(r.x0), round(r.y0), round(r.x1), round(r.y1))


def doc_limpio():
    d = pymupdf.open(PDF)
    for pagina in d:
        for l in lineas(pagina):
            c = l["caja"]
            if (c.y0 < 85 and c.x0 < 600 and l["tam"] <= 24) or (c.y0 > 1020 and l["tam"] <= 16):
                pagina.add_redact_annot(c + (-1, -1, 1, 1))
        pagina.apply_redactions(images=0, graphics=0, text=0)
    return d


def sin_copia(limpio, n, copia, nota):
    d = pymupdf.open()
    d.insert_pdf(limpio, from_page=n - 1, to_page=n - 1)
    pagina = d[0]
    lineas_copia = copia + nota
    if not lineas_copia:
        return d
    zona = pymupdf.Rect(lineas_copia[0]["caja"])
    for l in lineas_copia:
        zona |= l["caja"]
        pagina.add_redact_annot(l["caja"] + (-1, -1, 1, 1), fill=False)
    zona += (-30, -30, 20, 30)
    fotos = [pymupdf.Rect(i["bbox"]) for i in pagina.get_image_info()]

    def suelto(c):
        dentro_zona = zona.x0 <= c.x0 and c.x1 <= zona.x1 and zona.y0 <= c.y0 and c.y1 <= zona.y1
        return dentro_zona and not any((c + (-1, -1, 1, 1)).intersects(f) for f in fotos)

    for dr in pagina.get_drawings():
        c = dr["rect"]
        if not suelto(c):
            continue
        if max(c.width, c.height) <= 14 or min(c.width, c.height) <= 2:
            pagina.add_redact_annot(c + (-1, -1, 1, 1), fill=False)
    for b in pagina.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                c = pymupdf.Rect(s["bbox"])
                if len(s["text"].strip()) <= 2 and suelto(c):
                    pagina.add_redact_annot(c, fill=False)
    pagina.apply_redactions(images=0, graphics=1, text=0)
    return d


def guardar_webp(pagina, r, ruta):
    lado = max(r.width, r.height)
    escala = min(2.5, 2400 / lado)
    pix = pagina.get_pixmap(matrix=pymupdf.Matrix(escala, escala), clip=r, alpha=False)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    img.save(ruta, "WEBP", quality=82, method=6)


def svg_fiel(svg, pagina, r):
    copia = pymupdf.open(stream=svg.encode("utf-8"), filetype="svg")
    k = 0.5
    a = copia[0].get_pixmap(matrix=pymupdf.Matrix(k, k), alpha=False)
    b = pagina.get_pixmap(matrix=pymupdf.Matrix(k, k), clip=r, alpha=False)
    ia = Image.frombytes("RGB", (a.width, a.height), a.samples)
    ib = Image.frombytes("RGB", (b.width, b.height), b.samples).resize(ia.size)
    distinto = ImageChops.difference(ia, ib).convert("L").point(lambda v: 255 if v > 40 else 0)
    return sum(distinto.histogram()[255:]) / (ia.width * ia.height) < 0.002


def guardar_figura(d, n, r, ruta_base):
    pagina = d[n - 1]
    tiene_imagen = any(pymupdf.Rect(i["bbox"]).intersects(r) for i in pagina.get_image_info())
    for viejo in (ruta_base.with_suffix(".svg"), ruta_base.with_suffix(".webp")):
        viejo.unlink(missing_ok=True)
    if not tiene_imagen:
        tmp = pymupdf.open()
        p = tmp.new_page(width=r.width, height=r.height)
        p.show_pdf_page(p.rect, d, n - 1, clip=r)
        svg = p.get_svg_image(text_as_path=True)
        if len(svg) < 700_000 and svg_fiel(svg, pagina, r):
            ruta_base.with_suffix(".svg").write_text(svg, encoding="utf-8")
            return ruta_base.with_suffix(".svg").name
    guardar_webp(pagina, r, ruta_base.with_suffix(".webp"))
    return ruta_base.with_suffix(".webp").name


def descargas(pagina, copia):
    enlaces = [l for l in pagina.get_links() if l.get("uri")]
    todo = next((l["uri"] for l in enlaces if l["from"].x0 < 200), None)
    botones = []
    for l in enlaces:
        if l["from"].x0 < 200:
            continue
        texto = " ".join(x["plano"] for x in lineas(pagina) if x["caja"].intersects(l["from"]))
        texto = texto.replace("↓", "").strip()
        botones.append(f"@descarga {texto} | {l['uri']}")
    lineas_texto = []
    for b in parrafos(copia):
        t = re.sub(r"\s+", " ", b["texto"]).strip()
        if todo and "este enlace" in t:
            t = t.replace("este enlace ↓", f"[este enlace ↓]({todo})")
        lineas_texto.append(t)
    return "\n\n".join(lineas_texto), "\n".join(botones)


def importar_pagina(d, limpio, n, titulo_sub, ultimo_apartado):
    pagina = d[n - 1]
    cabecera, nota, copia, figura, graf = clasificar(pagina)
    sub = ""
    cab = sorted(cabecera, key=lambda l: (l["caja"].y0, l["caja"].x0))
    bloque_cab = [l for l in cab if l["caja"].y0 < 85 and l["caja"].x0 >= 180]
    if len(bloque_cab) >= 2:
        sub = bloque_cab[1]["plano"].strip()
    partes = []
    if sub and sub != titulo_sub and sub != ultimo_apartado:
        apartado = sub.split("·", 1)[1].strip() if "·" in sub and sub.split("·", 1)[0].strip() == titulo_sub else sub
        partes.append("# " + apartado)
    clases = []
    if es_oscuro(pagina):
        clases.append("oscuro")
    if n in DESCARGAS:
        texto, botones = descargas(pagina, copia)
        partes.append("::: descargas\n" + texto + "\n+++\n" + botones + "\n:::")
        return "\n\n".join(partes), sub
    propias = ([], []) if n in SOLO_PLANCHA else (copia, nota)
    hoja = sin_copia(limpio, n, *propias)
    r = region(hoja, 1, *propias, cabecera)
    plancha = PLANCHAS.get(n)
    if plancha == "@matices":
        titulo = next(l["plano"] for l in copia + figura if l["plano"].startswith("Matices de ") and l["plano"] != "Matices de color")
        plancha = "@matices " + slug(titulo[len("Matices de "):])
    if plancha is None and r is not None:
        r = pulir_region(r)
        nombre = guardar_figura(hoja, 1, r, IMG / f"p{n:03d}")
        alt = texto_figura(figura) or f"Lámina de la página {n} del PDF"
        plancha = f"@figura {nombre} | {alt}"
    copia_texto, nota_texto, tab = tabla(copia, nota)
    texto = "" if n in SOLO_PLANCHA else markdown_copia(copia_texto, tab)
    if nota_texto:
        texto += ("\n\n" if texto else "") + "> " + " ".join(l["plano"] for l in sorted(nota_texto, key=lambda l: l["caja"].y0))
    if texto and copia and grande(copia):
        clases.append("grande")
    if texto and plancha:
        partes.append(f"::: pliego {' '.join(clases)}".rstrip() + f"\n{texto}\n+++\n{plancha}\n:::")
    elif plancha:
        partes.append(f"::: lamina {' '.join(clases)}".rstrip() + f"\n{plancha}\n:::")
    elif texto:
        partes.append(f"::: texto {' '.join(clases)}".rstrip() + f"\n{texto}\n:::")
    return "\n\n".join(partes), sub


def escribir(ruta, contenido, forzar):
    if ruta.exists() and not forzar:
        return False
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(contenido, encoding="utf-8", newline="\n")
    return True


def cabecera_md(datos):
    return "---\n" + "".join(f"{k}: {v}\n" for k, v in datos.items()) + "---\n\n"


def lamina_completa(d, limpio, n):
    pagina = d[n - 1]
    nombre = f"p{n:03d}.webp"
    (IMG / nombre).unlink(missing_ok=True)
    guardar_webp(limpio[n - 1], pymupdf.Rect(PAGINA), IMG / nombre)
    texto = " ".join(l["plano"] for l in sorted(lineas(pagina), key=lambda l: (round(l["caja"].y0 / 8), l["caja"].x0)) if 85 <= l["caja"].y0 <= 1020)
    texto = re.sub(r"\s+", " ", texto).replace("|", "/").strip() or f"Lámina de la página {n} del PDF"
    return f"::: lamina completa\n@figura {nombre} | {texto}\n:::"


def colores(d):
    def spans(n):
        out = []
        for b in d[n - 1].get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    if s["text"].strip():
                        out.append((s["bbox"], s["text"].strip(), s["color"]))
        return out

    def ficha(n):
        filas = []
        sp = sorted(spans(n), key=lambda s: (round(s[0][1]), s[0][0]))
        nombres = [s for s in sp if 640 < s[0][0] < 700 and re.match(r"^[A-Z][A-Za-z ]+$", s[1]) and s[1] not in NO_NOMBRES]
        for s in nombres:
            y = s[0][1]
            vals = [t for t in sp if abs(t[0][1] - y - 34) < 14 and t[0][0] > 700]
            vals.sort(key=lambda t: t[0][0])
            if vals:
                filas.append((s[1], [v[1] for v in vals]))
        return filas

    def escala(n):
        sp = spans(n)
        hexes = sorted([s for s in sp if s[1].startswith("#") and s[0][0] > 640], key=lambda s: s[0][0])
        xs = [s[0][0] for s in hexes]
        aa = sorted(s[0][0] for s in sp if s[1] == "Aa")
        marca = [s[0][0] for s in sp if s[1] == "Brand"]
        def col(x):
            return min(range(len(xs)), key=lambda i: abs(xs[i] - x))
        return [h[1].upper() for h in hexes], [col(a) for a in aa], col(marca[0]) if marca else 4

    base = ficha(pagina_de("@paleta-base"))
    acentos = ficha(pagina_de("@acentos"))
    terciarios = ficha(pagina_de("@terciarios"))
    rampas = {}
    for n in sorted(k for k, v in PLANCHAS.items() if v == "@matices"):
        nombre = next(x[1] for x in spans(n) if x[1].startswith("Matices de ") and x[1] != "Matices de color")[11:]
        rampas[nombre] = escala(n)
    paleta = spans(pagina_de("@paleta-base"))
    grises = [x[1] for x in sorted(paleta, key=lambda x: x[0][0]) if x[1].startswith("#") and len(x[1]) > 2 and 700 < x[0][1] < 900]
    neutros = [x[1] for x in sorted(paleta, key=lambda x: x[0][0]) if x[1].startswith("#") and len(x[1]) > 2 and x[0][1] > 900]
    return base, acentos, terciarios, rampas, grises, neutros


def toml_colores(base, acentos, terciarios, rampas, grises, neutros):
    def ficha(nombre, vals, grupo):
        campos = ["hex", "rgb", "cmyk", "pantone"]
        out = f"[[{grupo}]]\nnombre = \"{nombre}\"\nclave = \"{slug(nombre)}\"\n"
        for k, v in zip(campos, vals):
            v = v.lstrip("#").upper() if k == "hex" else v
            out += f"{k} = \"{v}\"\n"
        por_clave = {slug(k): v for k, v in rampas.items()}
        if slug(nombre) in por_clave:
            hexes, aa, marca = por_clave[slug(nombre)]
            out += "escala = [" + ", ".join(f'"{h.lstrip("#")}"' for h in hexes) + "]\n"
            out += f"aa = {json.dumps(aa)}\nmarca = {marca}\n"
        return out + "\n"
    t = "grises = [" + ", ".join(f'"{h.lstrip("#")}"' for h in grises) + "]\n"
    t += "neutros = [" + ", ".join(f'"{h.lstrip("#")}"' for h in neutros) + "]\n\n"
    for nombre, vals in base:
        t += ficha(nombre, vals, "base")
    for nombre, vals in acentos:
        t += ficha(nombre, vals, "acentos")
    for nombre, vals in terciarios:
        t += ficha(nombre, vals, "terciarios")
    return t


def es_marca(dr):
    return dr.get("fill") is not None and sum(dr["fill"]) < 0.3


def dentro(dr, r, tol=1):
    c = dr["rect"]
    return c.x0 >= r[0] - tol and c.y0 >= r[1] - tol and c.x1 <= r[2] + tol and c.y1 <= r[3] + tol


def ruta_d(items, ox, oy):
    out, ultimo = [], None
    def f(x, y):
        return f"{x - ox:.2f} {y - oy:.2f}"
    for it in items:
        op = it[0]
        if op == "l":
            a, b = it[1], it[2]
            if ultimo is None or abs(ultimo.x - a.x) + abs(ultimo.y - a.y) > 0.01:
                out.append("M" + f(a.x, a.y))
            out.append("L" + f(b.x, b.y))
            ultimo = b
        elif op == "c":
            a, b, c, e = it[1:5]
            if ultimo is None or abs(ultimo.x - a.x) + abs(ultimo.y - a.y) > 0.01:
                out.append("M" + f(a.x, a.y))
            out.append("C" + f(b.x, b.y) + " " + f(c.x, c.y) + " " + f(e.x, e.y))
            ultimo = e
        elif op == "re":
            r = it[1]
            out.append(f"M{f(r.x0, r.y0)}L{f(r.x1, r.y0)}L{f(r.x1, r.y1)}L{f(r.x0, r.y1)}Z")
            ultimo = None
        elif op == "qu":
            q = it[1]
            out.append(f"M{f(q.ul.x, q.ul.y)}L{f(q.ur.x, q.ur.y)}L{f(q.lr.x, q.lr.y)}L{f(q.ll.x, q.ll.y)}Z")
            ultimo = None
    return "".join(out)


def atributos(dr):
    a = []
    if "f" in dr["type"] and dr.get("fill") is not None:
        a.append('fill="currentColor"')
        if dr.get("even_odd"):
            a.append('fill-rule="evenodd"')
    else:
        a.append('fill="none"')
    if "s" in dr["type"] and dr.get("color") is not None:
        a.append(f'stroke="currentColor" stroke-width="{dr.get("width") or 1:.2f}"')
        tapas = {0: "butt", 1: "round", 2: "square"}
        cap = dr.get("lineCap")
        if isinstance(cap, (list, tuple)):
            cap = cap[0]
        if cap in tapas:
            a.append(f'stroke-linecap="{tapas[cap]}"')
        union = {0: "miter", 1: "round", 2: "bevel"}.get(dr.get("lineJoin"))
        if union:
            a.append(f'stroke-linejoin="{union}"')
    return " ".join(a)


def svg_marca(dibujos, caja, ancho=None):
    x0, y0, x1, y1 = caja
    trazos = "".join(
        f'<path {atributos(dr)} d="{ruta_d(dr["items"], x0, y0)}"/>'
        for dr in dibujos if ruta_d(dr["items"], x0, y0))
    w, h = x1 - x0, y1 - y0
    tam = f'width="{ancho}" height="{ancho}"' if ancho else f'width="{w:.0f}" height="{h:.0f}"'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" {tam}>{trazos}</svg>'


def apretar(dibujos):
    u = None
    for dr in dibujos:
        u = dr["rect"] if u is None else u | dr["rect"]
    return (u.x0, u.y0, u.x1, u.y1)


def puntos(it):
    if it[0] == "re":
        return [it[1].tl, it[1].br]
    if it[0] == "qu":
        return [it[1].ul, it[1].lr]
    return [q for q in it[1:] if isinstance(q, pymupdf.Point)]


def franjas(valores):
    grupos = []
    for v in sorted(valores):
        if grupos and v - grupos[-1][-1] < 60:
            grupos[-1].append(v)
        else:
            grupos.append([v])
    return [(g[0], g[-1]) for g in grupos]


def celdas_sin_baldosa(trazos, lado=96):
    piezas = []
    for dr in trazos:
        for it in dr["items"]:
            ps = puntos(it)
            piezas.append((dr, it, ps, sum(q.x for q in ps) / len(ps), sum(q.y for q in ps) / len(ps)))
    cols = franjas([p[3] for p in piezas])
    filas = franjas([p[4] for p in piezas])

    def indice(franja, v):
        return next(i for i, (a, b) in enumerate(franja) if a <= v <= b)

    grupo = {}
    for dr, it, ps, cx, cy in piezas:
        grupo.setdefault((indice(filas, cy), indice(cols, cx)), []).append((dr, it, ps))
    centro_x = [[] for _ in cols]
    centro_y = [[] for _ in filas]
    for (f, c), lista in grupo.items():
        for dr, it, ps in lista:
            centro_x[c] += [q.x for q in ps]
            centro_y[f] += [q.y for q in ps]
    celdas = []
    for f, c in sorted(grupo):
        cx = (min(centro_x[c]) + max(centro_x[c])) / 2
        cy = (min(centro_y[f]) + max(centro_y[f])) / 2
        dib = []
        for dr, it, ps in grupo[(f, c)]:
            if dib and dib[-1]["origen"] is dr:
                dib[-1]["items"].append(it)
            else:
                dib.append(dict(dr, items=[it], origen=dr))
        celdas.append(((cx - lado / 2, cy - lado / 2, cx + lado / 2, cy + lado / 2), dib))
    return celdas


def marcas(d):
    SVG.mkdir(parents=True, exist_ok=True)
    ICONOS.mkdir(parents=True, exist_ok=True)
    logos = {nombre: (n, (660, 206, 1884, 1044)) for nombre, n in LOGOS.items()}
    for nombre, (n, r) in logos.items():
        dib = [x for x in d[n - 1].get_drawings() if dentro(x, r) and es_marca(x)]
        if not dib:
            continue
        svg = svg_marca(dib, apretar(dib))
        (SVG / f"{nombre}.svg").write_text(svg.replace("currentColor", "#111112"), encoding="utf-8")
        (SVG / f"{nombre}-blanco.svg").write_text(svg.replace("currentColor", "#FFFFFF"), encoding="utf-8")
    nombres = ["usuario", "buscar", "correo", "ajustes", "reloj", "mas",
               "globo", "documento", "calendario", "calendario-mas", "cerrar", "menos",
               "flecha-derecha", "flecha-izquierda", "flecha-arriba", "flecha-abajo", "flecha-diagonal", "girar",
               "chevron-derecha", "chevron-izquierda", "chevron-arriba", "chevron-abajo", "descargar", "check"]
    p = d[pagina_de("@iconos") - 1]
    todos = [x for x in p.get_drawings() if x["rect"].x0 > 640 and 120 < x["rect"].y0 < 1044]
    baldosas = [x for x in todos if abs(x["rect"].width - x["rect"].height) < 1 and 80 < x["rect"].width < 140 and not es_marca(x)]
    baldosas.sort(key=lambda x: (round(x["rect"].y0 / 20), x["rect"].x0))
    celdas = []
    for b in baldosas:
        r = b["rect"]
        dib = [x for x in todos if x is not b and dentro(x, (r.x0, r.y0, r.x1, r.y1)) and not (abs(x["rect"].width - r.width) < 1 and abs(x["rect"].height - r.height) < 1)]
        celdas.append(((r.x0, r.y0, r.x1, r.y1), dib))
    if not baldosas:
        celdas = celdas_sin_baldosa([x for x in todos if "s" in x["type"]])
    hechos = 0
    for nombre, (caja, dib) in zip(nombres, celdas):
        if not dib:
            continue
        svg = svg_marca(dib, caja, 24)
        (ICONOS / f"{nombre}.svg").write_text(svg.replace("currentColor", "#111112"), encoding="utf-8")
        hechos += 1
    return hechos


def portada(d):
    p = pymupdf.open(PDF)[0]
    for r in ((30, 20, 1320, 380), (30, 1020, 1600, 1060)):
        p.add_redact_annot(pymupdf.Rect(r))
    p.apply_redactions(images=0, graphics=1, text=0)
    pix = p.get_pixmap(matrix=pymupdf.Matrix(1.33, 1.33), alpha=False)
    Image.frombytes("RGB", (pix.width, pix.height), pix.samples).save(IMG / "portada.webp", "WEBP", quality=80, method=6)


def intro(d):
    p = d[1]
    izq, der = [], []
    for l in lineas(p):
        if 85 < l["caja"].y0 < 1020:
            (izq if l["caja"].x0 < 600 else der).append(l)
    return markdown_copia(izq), markdown_copia(der)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sobrescribir", action="store_true")
    ap.add_argument("--paginas", type=int, nargs="*")
    args = ap.parse_args()
    IMG.mkdir(parents=True, exist_ok=True)
    d = pymupdf.open(PDF)
    limpio = doc_limpio()
    solo = set(args.paginas or [])
    hechos = 0
    if not solo:
        portada(d)
        print("iconos:", marcas(d))
        a, b = intro(d)
        hechos += escribir(CONTENIDO / "_portada.md", cabecera_md({"titulo": "Squirrel", "subtitulo": "Brand Guidelines", "version": "Versión 1.0.3", "fecha": "Octubre. 2026"}) + a + "\n\n+++\n\n" + b + "\n", args.sobrescribir)
        base, acentos, terciarios, rampas, grises, neutros = colores(d)
        (CONTENIDO / "datos").mkdir(parents=True, exist_ok=True)
        hechos += escribir(CONTENIDO / "datos" / "colores.toml", toml_colores(base, acentos, terciarios, rampas, grises, neutros), args.sobrescribir)
    for i, (num, titulo, subs, paginas_sec) in enumerate(SECCIONES):
        carpeta = CONTENIDO / f"{i:02d}-{slug(titulo)}"
        cuerpo = ""
        if paginas_sec and (not solo or solo & set(paginas_sec)):
            cuerpo = "\n\n".join(lamina_completa(d, limpio, n) for n in paginas_sec)
        if not solo or (paginas_sec and solo & set(paginas_sec)):
            hechos += escribir(carpeta / "_seccion.md", cabecera_md({"numero": num, "titulo": titulo, "paginas": ", ".join(map(str, paginas_sec))} if paginas_sec else {"numero": num, "titulo": titulo}) + cuerpo + ("\n" if cuerpo else ""), args.sobrescribir or bool(solo))
        for numero, titulo_sub, paginas in subs:
            if solo and not solo & set(paginas):
                continue
            ultimo = titulo_sub
            trozos = []
            for n in paginas:
                md, sub = importar_pagina(d, limpio, n, titulo_sub, ultimo)
                if sub:
                    ultimo = sub
                trozos.append(md)
            nombre = f"{numero.replace('.', '-')}-{slug(titulo_sub)}.md"
            datos = {"numero": numero, "titulo": titulo_sub, "paginas": ", ".join(map(str, paginas))}
            hechos += escribir(carpeta / nombre, cabecera_md(datos) + "\n\n".join(t for t in trozos if t) + "\n", args.sobrescribir or bool(solo))
            print(numero, titulo_sub, flush=True)
    print("archivos escritos:", hechos)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
