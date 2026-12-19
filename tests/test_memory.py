import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

import Nully
from nully import memory


class MemoryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)
        legacy = sqlite3.connect(self.path / "notas.sqlite")
        legacy.execute("CREATE TABLE notas(id INTEGER PRIMARY KEY, texto TEXT, data TEXT DEFAULT CURRENT_TIMESTAMP)")
        legacy.execute("INSERT INTO notas VALUES(7,'Café azul','2025-01-01')")
        legacy.commit()
        legacy.close()
        self.db = Nully.banco(self.path)
        self.addCleanup(self.db.close)

    def test_legacy_edit_and_reopen(self):
        note, = memory.load(self.db)
        self.assertEqual(note, memory.Note(7, "Café azul", "2025-01-01", "Semântica"))
        memory.edit(self.db, note, "Café verde", "Preferências")
        with Nully.closing(Nully.banco(self.path)) as reopened:
            self.assertEqual(memory.load(reopened), [memory.Note(7, "Café verde", note.data, "Preferências")])
        with self.assertRaises(ValueError):
            memory.edit(self.db, note, "Edição obsoleta", "Identidade")

    def test_delete_does_not_leak_category_to_reused_id(self):
        memory.edit(self.db, memory.load(self.db)[0], "Café", "Identidade")
        with self.db:
            self.db.execute("DELETE FROM notas")
            self.db.execute("INSERT INTO notas(id,texto) VALUES(7,'Outra')")
        self.assertEqual(memory.load(self.db)[0].categoria, "Semântica")

    def test_relevance_accents_limit_and_no_match(self):
        for text in ("Azul", "Café", "Café quente", "Rio"):
            Nully.guardar(self.db, text)
        notes = memory.load(self.db)
        self.assertEqual([n.id for n in memory.search(notes, "Qual meu cafe azul?", True)], [7, 10, 9])
        for query in ("", "qual meu", "carro"):
            self.assertFalse(memory.search(notes, query, True))

    def test_export_exclusive(self):
        dest = self.path / "nota.json"
        memory.export(dest, memory.load(self.db))
        with self.assertRaises(FileExistsError):
            memory.export(dest, [])
        self.assertEqual(json.loads(dest.read_text(encoding="utf-8"))[0]["texto"], "Café azul")

    def test_automatic_permission_persists_and_can_be_revoked(self):
        def matches():
            return memory.suggestions(self.db, "cafe", "Automático", set())
        self.assertEqual(matches(), [])
        note = memory.load(self.db)[0]
        memory.edit(self.db, note, note.texto, note.categoria, True)
        for i in range(4):
            Nully.guardar(self.db, f"Café privado {i}")
        with Nully.closing(Nully.banco(self.path)) as reopened:
            allowed, = memory.suggestions(reopened, "cafe", "Automático", set())
            self.assertEqual(allowed.id, 7)
        self.assertFalse(memory.suggestions(self.db, "cafe", "Automático", {7}))
        memory.edit(self.db, allowed, allowed.texto, allowed.categoria, False)
        with self.assertRaises(ValueError):
            memory.edit(self.db, allowed, allowed.texto, allowed.categoria, True)
        self.assertEqual(matches(), [])

    def test_legacy_changes_revoke_automatic_permission(self):
        note, = memory.load(self.db)
        for sql in ("UPDATE notas SET texto='Café preto'", "DELETE FROM notas"):
            memory.edit(self.db, note, note.texto, note.categoria, True)
            with self.db:
                self.db.execute(sql)
            self.assertFalse(self.db.execute("SELECT * FROM notas_automaticas").fetchall())
            if sql.startswith("UPDATE"):
                note, = memory.load(self.db)

    def test_invalid_edits_preserve_original(self):
        note, = memory.load(self.db)
        for text, category in ((" ", "Identidade"), ("abc", "Inválida")):
            with self.assertRaises(ValueError):
                memory.edit(self.db, note, text, category)
        self.assertEqual(memory.load(self.db), [note])
