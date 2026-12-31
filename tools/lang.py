"""La versión en español: assets/es.txt da la traducción de cada texto inglés. Sin ella, todo se queda como está."""
import os
from pathlib import Path

from tiles import EXTRA, fail


class Lang:
    def __init__(self, path=None):
        self.path, self.table, self.used = path, {}, set()
        for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines() if path else [], 1):
            line = line.strip()
            if not line or line.startswith(";"):
                continue
            parts = line.split('"')
            if len(parts) != 5 or parts[0] or parts[2].strip() != "=" or parts[4] or parts[1] in self.table:
                fail(f"{Path(path).name}:{n}: se espera \"INGLÉS\" = \"ESPAÑOL\", una vez cada texto: {line}")
            self.table[parts[1]] = parts[3]
        self.letters = {c for es in self.table.values() for c in es if c in EXTRA}

    def __call__(self, text, hud=False):
        if not self.path:
            return text
        if text not in self.table:
            fail(f"{Path(self.path).name}: falta la traducción de \"{text}\"")
        self.used.add(text)
        es = self.table[text]
        if hud and set(es) & set(EXTRA):
            fail(f"\"{es}\" sale durante la partida y no puede llevar letras especiales")
        return es

    def lines(self, lines):
        """Las líneas de un bloque de story.txt; | parte una en dos."""
        return [part for line in lines for part in self(line).split("|")]

    def check(self):
        unused = [t for t in self.table if t not in self.used] if self.path else []
        if unused:
            fail(f"{Path(self.path).name}: traducciones que no usa nadie: {unused}")


def from_env(root):
    """Para las pruebas: NES_IDIOMA=es prueba la ROM en español."""
    return Lang(root / "assets" / "es.txt" if os.environ.get("NES_IDIOMA") == "es" else None)
