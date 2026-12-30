#!/usr/bin/env python3
"""Rehace PLAN.html a partir de PLAN.md: python docs/plan/pagina.py

Entiende lo que usa el plan: títulos, párrafos, listas, tablas, imágenes, código, negrita y enlaces.
"""
import html
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
# el nombre de cada sección en la barra de arriba, en su orden
SHORT = "Ajustes Resumen Historia Voces Elementos Recorrido Dificultad Niveles Motor Agentes Riesgos Decisiones Fuera Pruebas Seguir".split()


def inline(text):
    out = ""
    for part in re.split(r"(`[^`]+`)", text):
        if part.startswith("`") and len(part) > 1:
            out += "<code>" + html.escape(part[1:-1]) + "</code>"
            continue
        part = html.escape(part, quote=False).replace("&lt;br&gt;", "<br>")
        part = re.sub(r"(?<=\d) (?=\d{3}\b)", "\u00a0", part)             # 8 192 no se parte entre dos líneas
        part = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", part)
        out += re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', part)
    return out


def anchor(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower().translate(str.maketrans("áéíóúñ", "aeioun"))).strip("-")


def table(lines):
    rows = [[cell.strip() for cell in line.strip("|").split("|")] for line in lines]
    head, body = rows[0], rows[2:]
    kind = "num" if len(head) > 6 else "stack" if len(head) > 3 else ""
    top = "".join(f"<th>{inline(c)}</th>" for c in head)
    # una celda vacía al final se pierde al quitar las barras: se completa
    cells = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row + [""] * (len(head) - len(row))) + "</tr>" for row in body)
    return (f'<div class="scroll{" lim" if head[0] == "Letra" else ""}"><table class="{kind}"><thead><tr>{top}</tr></thead>'
            f"<tbody>{cells}</tbody></table></div>")


def convert(lines):
    """Devuelve lo que va antes de la primera sección, las secciones y sus (ancla, título)."""
    out, sections, first, i = [], [], None, 0

    def block(match):
        """Las líneas seguidas, desde esta, que cumplen algo."""
        end = i
        while end < len(lines) and match(lines[end]):
            end += 1
        return lines[i:end]

    while i < len(lines):
        line, used = lines[i], 1
        if line.startswith("## "):
            title = re.sub(r"^\d+\. ", "", line[3:])            # el ancla va sin número; el título lo lleva, porque el texto cita secciones
            if sections:
                out.append("</section>")
            else:
                first = len(out)
            sections.append(anchor(title))
            out.append(f'<section id="{anchor(title)}"><h2>{inline(line[3:])}</h2>')
        elif line.startswith("### "):
            level = re.match(r"Nivel (\d+): (.+)", line[4:])
            out.append(f'<h3 id="{anchor(line[4:])}"' + (f' class="nv"><span>Nivel {level[1]}</span> {inline(level[2])}</h3>' if level
                                                         else f">{inline(line[4:])}</h3>"))
        elif line.startswith("!["):
            alt, src = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", line).groups()
            name = Path(src).stem
            kind = "bo" if name.startswith("nivel") else "ancha" if name.startswith("ruta") or name in ("jefes2", "trajes", "tablero", "castillo") else "en" if name.startswith("enemigos") else name
            if name != "mapa":                                  # el mapa va en la cabecera
                picture = f'<img class="{kind}" src="{src}" alt="{html.escape(alt)}">'
                out.append(f"<figure>{picture}<figcaption>{inline(alt)}</figcaption></figure>" if name.startswith("ruta") else picture)
        elif line.startswith("```"):
            used = lines.index("```", i + 1) - i + 1
            out.append("<pre>" + html.escape("\n".join(lines[i + 1:i + used - 1])) + "</pre>")
        elif line.startswith("|"):
            rows = block(lambda text: text.startswith("|"))
            used = len(rows)
            out.append(table(rows))
        elif re.match(r"(- |\d+\. )", line):
            items = block(lambda text: re.match(r"(- |\d+\. )", text))
            used, tag = len(items), "ul" if line[0] == "-" else "ol"
            out.append(f"<{tag}>" + "".join("<li>" + inline(re.sub(r"^(- |\d+\. )", "", item)) + "</li>" for item in items) + f"</{tag}>")
        elif line.strip() and not line.startswith("# "):
            out.append(f'<p{" class=lim" if line == "**Tramos**" else ""}>{inline(line)}</p>')
        i += used
    out.append("</section>")
    return "".join(out[:first]), "\n".join(out[first:]), sections


def main():
    plan = (ROOT / "PLAN.md").read_text(encoding="utf-8").split("\n")
    intro, body, sections = convert(plan)
    # la cabecera dice lo que esté en negrita en el primer párrafo del plan
    state = " ".join(part.rstrip(".") + "." for part in re.findall(r"\*\*(.+?)\*\*", plan[2]))
    assert len(sections) == len(SHORT), f"{len(sections)} secciones y {len(SHORT)} nombres en SHORT"
    nav = "".join(f'<a href="#{where}">{name}</a>' for where, name in zip(sections, SHORT))
    page = (HERE / "plantilla.html").read_text(encoding="utf-8")
    for mark, text in (("{{nav}}", nav), ("{{estado}}", state), ("{{intro}}", intro), ("{{cuerpo}}", body)):
        page = page.replace(mark, text)
    (ROOT / "PLAN.html").write_text(page, encoding="utf-8", newline="\n")
    print(f"PLAN.html: {len(page) // 1024} KB, {len(sections)} secciones")


if __name__ == "__main__":
    main()
