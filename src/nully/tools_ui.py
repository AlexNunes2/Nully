"""Permissões dos comandos da sessão."""

import tkinter as tk
from pathlib import Path
from threading import Thread
from tkinter import messagebox, ttk
from typing import Callable

from .tools import APPS, Policy, save_policy


def configure(parent: tk.Tk, policy: Policy, save: Callable[[Policy], None], folder: Path) -> None:
    dialog = tk.Toplevel(parent)
    dialog.title("Ferramentas do Windows")
    dialog.transient(parent)
    panel = ttk.Frame(dialog, padding=18)
    panel.pack(fill="both", expand=True)
    level = tk.IntVar(dialog, policy.level)
    simulate = tk.BooleanVar(dialog, policy.simulate)
    remember = tk.BooleanVar(dialog, policy.remember)
    allowed = {key: tk.BooleanVar(dialog, key in policy.allowed) for key in APPS}
    ttk.Label(panel, text="Comandos por texto e voz", font=("Segoe UI", 13, "bold")).pack(anchor="w")
    ttk.Label(panel, text="Cada pedido de abertura exige confirmação.").pack(anchor="w", pady=6)
    for value, label in enumerate(("0 · Conversa", "1 · Horário e espaço livre", "2 · Consultas e abertura com confirmação")):
        ttk.Radiobutton(panel, text=label, value=value, variable=level).pack(anchor="w")
    ttk.Separator(panel).pack(fill="x", pady=10)
    ttk.Checkbutton(panel, text="Simular abertura sem iniciar aplicativos", variable=simulate).pack(anchor="w")
    ttk.Label(panel, text="Aplicativos permitidos no nível 2").pack(anchor="w", pady=6)
    for key, (label, _) in APPS.items():
        ttk.Checkbutton(panel, text=label, variable=allowed[key]).pack(anchor="w")
    ttk.Separator(panel).pack(fill="x", pady=10)
    ttk.Checkbutton(panel, text="Lembrar configurações neste computador", variable=remember).pack(anchor="w")
    ttk.Label(panel, text="Desmarque e clique em Aplicar para apagar as preferências salvas.").pack(anchor="w", pady=6)
    ttk.Label(panel, text="Registro local em acoes.jsonl junto às notas, sem o conteúdo dos pedidos.").pack(anchor="w")

    def apply() -> None:
        new = Policy(level.get(), simulate.get(),
                     frozenset(k for k, v in allowed.items() if v.get()), remember.get())
        if not (new.remember or policy.remember):
            save(new)
            dialog.destroy()
            return
        controls = [w for w in panel.winfo_children() if isinstance(
            w, (ttk.Button, ttk.Radiobutton, ttk.Checkbutton))]
        for control in controls:
            control.state(["disabled"])
        dialog.protocol("WM_DELETE_WINDOW", lambda: None)
        saved = False

        def persist() -> None:
            nonlocal saved
            try:
                save_policy(folder, new)
                saved = True
            except OSError:
                saved = False

        def complete() -> None:
            if worker.is_alive():
                dialog.after(30, complete)
            elif saved:
                save(new)
                dialog.destroy()
            else:
                for control in controls:
                    control.state(["!disabled"])
                dialog.protocol("WM_DELETE_WINDOW", dialog.destroy)
                messagebox.showerror("Ferramentas", "Não foi possível atualizar as preferências. "
                                     "As configurações anteriores foram mantidas.", parent=dialog)

        worker = Thread(target=persist)
        worker.start()
        dialog.after(30, complete)

    ttk.Button(panel, text="Aplicar", command=apply).pack(side="right", pady=(12, 0))
    ttk.Button(panel, text="Cancelar", command=dialog.destroy).pack(side="right", padx=6, pady=(12, 0))
    dialog.grab_set()
