"""Consulta e edição explícita de memórias."""

import sqlite3
import tkinter as tk
from pathlib import Path
from threading import Thread
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText
from typing import Callable

from . import memory


def manage(parent: tk.Tk, db: sqlite3.Connection, request: str,
           refresh: Callable[[int | None], None]) -> None:
    notes = memory.load(db)
    window = tk.Toplevel(parent)
    window.title("Memórias locais")
    window.transient(parent)
    window.geometry("680x530")
    frame = ttk.Frame(window, padding=14)
    frame.pack(fill="both", expand=True)
    query = tk.StringVar()
    bar = ttk.Frame(frame)
    bar.pack(fill="x")
    entry = ttk.Entry(bar, textvariable=query)
    entry.pack(side="left", fill="x", expand=True)
    status = tk.StringVar()
    ttk.Label(frame, textvariable=status).pack(anchor="w", pady=6)
    results = tk.Listbox(frame, height=7, exportselection=False)
    results.pack(fill="both", expand=True)
    category = ttk.Combobox(frame, values=memory.CATEGORIES, state="readonly")
    category.pack(anchor="w", pady=6)
    automatic = tk.BooleanVar(window, False)
    permission = ttk.Checkbutton(frame, variable=automatic, text="Permitir uso desta nota no modo Automático")
    permission.pack(anchor="w")
    editor = ScrolledText(frame, wrap="word", height=7)
    editor.pack(fill="both", expand=True)
    ttk.Label(frame, text="Apenas notas salvas podem ser incluídas ou exportadas. O JSON contém texto simples.").pack(anchor="w", pady=6)
    actions = ttk.Frame(frame)
    actions.pack(fill="x")
    current = None
    visible = []

    def dirty() -> bool:
        return current is not None and (editor.get("1.0", "end-1c") != current.texto
                                        or category.get() != current.categoria
                                        or automatic.get() != current.automatico)

    def discard() -> bool:
        return not dirty() or messagebox.askyesno("Edição", "Descartar alterações não salvas?", parent=window)

    def show(suggest: bool = False) -> None:
        nonlocal current, visible
        if not discard():
            return
        current = None
        editor.configure(state="normal")
        editor.delete("1.0", "end")
        editor.configure(state="disabled")
        category.set("")
        category.configure(state="disabled")
        automatic.set(False)
        permission.configure(state="disabled")
        results.delete(0, "end")
        visible = memory.search(notes, request if suggest else query.get(), suggest)
        for n in visible:
            results.insert("end", f"{n.id} · {n.categoria} · {' '.join(n.texto.split())[:85]}")
        label = "Sugestões para o pedido" if suggest else "Resultados"
        status.set(f"{label} ({len(visible)}) — selecione uma nota para revisar.")

    def select(event: tk.Event) -> None:
        nonlocal current
        if not results.curselection():
            return
        note = visible[results.curselection()[0]]
        if note == current:
            return
        if not discard():
            results.selection_clear(0, "end")
            results.selection_set(visible.index(current))
            return
        current = note
        category.configure(state="readonly")
        category.set(note.categoria)
        automatic.set(note.automatico)
        permission.configure(state="normal")
        editor.configure(state="normal")
        editor.delete("1.0", "end")
        editor.insert("1.0", note.texto)

    def export_note(path: Path, note: memory.Note) -> None:
        result = ["Nota exportada em JSON."]

        def write() -> None:
            try:
                memory.export(path, [note])
            except FileExistsError:
                result[0] = "O arquivo já existe. Escolha outro nome."
            except OSError:
                result[0] = "Não foi possível exportar. Confira a pasta e as permissões."

        task = Thread(target=write)

        def check() -> None:
            if task.is_alive():
                window.after(100, check)
            else:
                export_button.configure(state="normal")
                status.set(result[0])

        export_button.configure(state="disabled")
        status.set("Exportando nota…")
        task.start()
        check()

    def act(action: str) -> None:
        if current is None:
            status.set("Selecione uma nota.")
            return
        if action != "save" and dirty():
            status.set("Salve a edição antes de continuar.")
            return
        try:
            if action == "export":
                name = filedialog.asksaveasfilename(parent=window, defaultextension=".json",
                    filetypes=[("JSON", "*.json")], confirmoverwrite=False)
                if name:
                    export_note(Path(name), current)
                return
            if action == "save":
                memory.edit(db, current, editor.get("1.0", "end-1c"), category.get(), automatic.get())
            refresh(current.id if action == "include" else None)
            window.destroy()
        except ValueError as error:
            status.set(str(error))
        except (OSError, sqlite3.Error):
            status.set("Falha ao gravar. Confira as permissões e o espaço disponível.")

    results.bind("<<ListboxSelect>>", select)
    entry.bind("<Return>", lambda _: show())
    ttk.Button(bar, text="Buscar", command=show).pack(side="left")
    ttk.Button(bar, text="Todas", command=lambda: (query.set(""), show())).pack(side="left")
    ttk.Button(bar, text="Sugerir pelo pedido", command=lambda: show(True)).pack(side="left")
    for label, key in (("Salvar edição", "save"), ("Incluir no contexto", "include")):
        ttk.Button(actions, text=label, command=lambda k=key: act(k)).pack(side="left", padx=3)
    export_button = ttk.Button(actions, text="Exportar nota", command=lambda: act("export"))
    export_button.pack(side="left", padx=3)
    window.protocol("WM_DELETE_WINDOW", lambda: discard() and window.destroy())
    show(bool(request.strip()))
    window.grab_set()
    entry.focus_set()
