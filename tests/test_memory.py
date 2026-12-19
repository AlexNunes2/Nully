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

    def test_invalid_edits_preserve_original(self):
        note, = memory.load(self.db)
        for text, category in ((" ", "Identidade"), ("abc", "Inválida")):
            with self.assertRaises(ValueError):
                memory.edit(self.db, note, text, category)
        self.assertEqual(memory.load(self.db), [note])
