"""Memórias sobre o esquema de notas da Nully."""

import json
import re
import sqlite3
import unicodedata
from dataclasses import asdict, dataclass
from pathlib import Path

CATEGORIES = ("Semântica", "Identidade", "Preferências", "Episódica", "Operacional")
MODES = ("Manual", "Assistido", "Automático")
STOP = set("que qual quais como para por uma meu minha meus minhas sobre dos das com voce nully onde quando esta sao tem".split())


@dataclass(frozen=True)
class Note:
    id: int
    texto: str
    data: str
    categoria: str
    automatico: bool = False


def initialize(db: sqlite3.Connection) -> None:
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("""CREATE TABLE IF NOT EXISTS categorias_notas(
        nota_id INTEGER PRIMARY KEY REFERENCES notas(id) ON DELETE CASCADE,
        categoria TEXT NOT NULL)""")
    # Versões antigas podem excluir notas sem habilitar chaves estrangeiras.
    db.execute("""CREATE TRIGGER IF NOT EXISTS limpar_categoria AFTER DELETE ON notas
        BEGIN DELETE FROM categorias_notas WHERE nota_id=OLD.id; END""")
    db.execute("""CREATE TABLE IF NOT EXISTS notas_automaticas(
        nota_id INTEGER PRIMARY KEY REFERENCES notas(id) ON DELETE CASCADE)""")
    for event in ("DELETE", "UPDATE"):
        db.execute(f"""CREATE TRIGGER IF NOT EXISTS revogar_auto_{event} AFTER {event} ON notas
            BEGIN DELETE FROM notas_automaticas WHERE nota_id=OLD.id; END""")


def load(db: sqlite3.Connection, *, authorized_only: bool = False) -> list[Note]:
    rows = db.execute("""SELECT n.id,n.texto,n.data,COALESCE(c.categoria,?),a.nota_id
        FROM notas n LEFT JOIN categorias_notas c ON n.id=c.nota_id
        LEFT JOIN notas_automaticas a ON n.id=a.nota_id
        WHERE ? = 0 OR a.nota_id IS NOT NULL
        ORDER BY n.id DESC""", (CATEGORIES[0], authorized_only))
    return [Note(*row[:4], row[4] is not None) for row in rows]


def edit(db: sqlite3.Connection, note: Note, text: str, category: str, automatic: bool = False) -> None:
    if not text.strip() or category not in CATEGORIES:
        raise ValueError("Informe o texto e escolha uma categoria.")
    with db:
        changed = db.execute("""UPDATE notas SET texto=? WHERE id=? AND texto=?
            AND EXISTS(SELECT 1 FROM notas_automaticas WHERE nota_id=notas.id)=?""",
            (text.strip(), note.id, note.texto, note.automatico))
        if not changed.rowcount:
            raise ValueError("Nota alterada ou excluída. Reabra o gerenciador.")
        db.execute("INSERT OR REPLACE INTO categorias_notas VALUES (?,?)", (note.id, category))
        if automatic:
            db.execute("INSERT INTO notas_automaticas VALUES (?)", (note.id,))


def terms(text: str) -> set[str]:
    normalized = unicodedata.normalize("NFD", text.casefold())
    return set(re.findall(r"\w+", "".join(c for c in normalized if not unicodedata.combining(c))))


def search(notes: list[Note], query: str, suggest: bool = False) -> list[Note]:
    words = terms(query)
    if suggest:
        words = {w for w in words - STOP if len(w) >= 3}
    if not words:
        return [] if suggest or query.strip() else notes
    scored = [(len(words & terms(n.texto + " " + n.categoria)), n) for n in notes]
    scored.sort(key=lambda pair: (pair[0], pair[1].id), reverse=True)
    matches = [n for score, n in scored if score]
    return matches[:3] if suggest else matches


def suggestions(db: sqlite3.Connection, query: str, mode: str, selected: set[int]) -> list[Note]:
    if mode not in ("Assistido", "Automático") or not query.strip():
        return []
    eligible = [n for n in load(db, authorized_only=mode == "Automático") if n.id not in selected]
    return search(eligible, query, suggest=True)


def export(path: Path, notes: list[Note]) -> None:
    with path.open("x", encoding="utf-8") as output:
        json.dump([asdict(n) for n in notes], output, ensure_ascii=False, indent=2)
