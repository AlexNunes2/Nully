"""Ciclo de vida da janela, sempre na thread do Tk."""

from collections.abc import Callable
import sys
import tkinter as tk
from typing import Protocol


class Icon(Protocol):
    action: str

    def close(self) -> None: ...


def create_icon() -> Icon:
    from .windows_tray import WindowsIcon
    return WindowsIcon()


class Tray:
    def __init__(self, window: tk.Tk, status: tk.StringVar, audio_busy: Callable[[], bool],
                 cancel: Callable[[], None], shutdown: Callable[[], None]) -> None:
        self.window = window
        self.status = status
        self.audio_busy = audio_busy
        self.cancel = cancel
        self.shutdown = shutdown
        self.icon: Icon | None = None
        self.pending = False
        self.timer: str | None = None
        self.closed = False
        window.protocol("WM_DELETE_WINDOW", self.hide if sys.platform == "win32" else self.exit)

    @property
    def visible(self) -> bool:
        return not (self.pending or self.closed or self.icon is not None)

    def hide(self) -> None:
        if not self.visible:
            return
        if self.window.grab_current() is not None:
            self.status.set("Feche o diálogo antes de enviar a Nully para a bandeja.")
            return
        self.pending = True
        if self.audio_busy():
            self.cancel()
            self.status.set("Encerrando o áudio antes de ir para a bandeja…")
        self._hide_when_ready()

    def _hide_when_ready(self) -> None:
        self.timer = None
        if self.audio_busy():
            self.timer = self.window.after(100, self._hide_when_ready)
            return
        self.pending = False
        if self.window.grab_current() is not None:
            return
        try:
            self.icon = create_icon()
            self.window.withdraw()
        except (OSError, ImportError, AttributeError, tk.TclError):
            self._remove()
            self.status.set("Bandeja indisponível. Use Sair para encerrar a Nully.")
            return
        self.timer = self.window.after(100, self._poll)

    def _poll(self) -> None:
        self.timer = None
        if self.icon is None:
            return
        if self.icon.action == "exit":
            self.exit()
        elif self.icon.action == "open":
            self.window.deiconify()
            self.window.lift()
            self._remove()
            self.status.set("Nully restaurada. Microfone desligado.")
        else:
            self.timer = self.window.after(100, self._poll)

    def _remove(self) -> None:
        if self.timer is not None:
            self.window.after_cancel(self.timer)
            self.timer = None
        if self.icon is not None:
            self.icon.close()
            self.icon = None

    def exit(self) -> None:
        if not self.closed:
            self.closed = True
            self._remove()
            self.shutdown()
