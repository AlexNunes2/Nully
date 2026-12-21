"""Permissões dos comandos da sessão."""

import tkinter as tk
from tkinter import ttk
from typing import Callable

from .tools import APPS, Policy


def configure(parent: tk.Tk, policy: Policy, save: Callable[[Policy], None]) -> None:
    dialog = tk.Toplevel(parent)
    dialog.title("Ferramentas do Windows")
    dialog.transient(parent)
    panel = ttk.Frame(dialog, padding=18)
    panel.pack(fill="both", expand=True)
    level = tk.IntVar(dialog, policy.level)
    simulate = tk.BooleanVar(dialog, policy.simulate)
    allowed = {key: tk.BooleanVar(dialog, key in policy.allowed) for key in APPS}
    ttk.Label(panel, text="Comandos por texto e voz", font=("Segoe UI", 13, "bold")).pack(anchor="w")
    ttk.Label(panel, text="Estas escolhas valem até fechar a Nully. Os botões manuais são independentes.").pack(anchor="w", pady=6)
    for value, label in enumerate(("0 · Conversa", "1 · Horário e espaço livre", "2 · Consultas e abertura com confirmação")):
        ttk.Radiobutton(panel, text=label, value=value, variable=level).pack(anchor="w")
    ttk.Separator(panel).pack(fill="x", pady=10)
    ttk.Checkbutton(panel, text="Simular abertura sem iniciar aplicativos", variable=simulate).pack(anchor="w")
    ttk.Label(panel, text="Aplicativos permitidos no nível 2").pack(anchor="w", pady=6)
    for key, (label, _) in APPS.items():
        ttk.Checkbutton(panel, text=label, variable=allowed[key]).pack(anchor="w")
    ttk.Label(panel, text="Exemplo de pedido: Abra a calculadora.").pack(anchor="w", pady=6)
    ttk.Label(panel, text="Registro local em acoes.jsonl junto às notas, sem o conteúdo dos pedidos.").pack(anchor="w")

    def apply() -> None:
        save(Policy(level.get(), simulate.get(), frozenset(k for k, v in allowed.items() if v.get())))
        dialog.destroy()

    ttk.Button(panel, text="Aplicar", command=apply).pack(side="right", pady=(12, 0))
    ttk.Button(panel, text="Cancelar", command=dialog.destroy).pack(side="right", padx=6, pady=(12, 0))
    dialog.grab_set()
