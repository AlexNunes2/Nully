"""Amostragem opcional da RAM residente do processo atual no Windows."""

from __future__ import annotations

import ctypes as ct
from ctypes import wintypes as wt
from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
from threading import Thread
import tkinter as tk
from tkinter import ttk


class _Counters(ct.Structure):
    _fields_ = [
        ("size", wt.DWORD), ("faults", wt.DWORD),
        ("peak", ct.c_size_t), ("resident", ct.c_size_t),
        ("remaining", ct.c_size_t * 6),
    ]


@dataclass(frozen=True)
class Usage:
    resident: int
    installed: int

    @property
    def high(self) -> bool:
        return self.resident * 10 >= self.installed

    def label(self) -> str:
        percent = 100 * self.resident / self.installed
        prefix = "Atenção · " if self.high else ""
        return f"{prefix}{self.resident / 2**20:.0f} MiB · {percent:.2f}% / 10%".replace(".", ",")


@lru_cache(maxsize=1)
def _kernel() -> ct.WinDLL:
    kernel = ct.WinDLL("kernel32", use_last_error=True)
    kernel.GetPhysicallyInstalledSystemMemory.argtypes = [ct.POINTER(ct.c_ulonglong)]
    kernel.GetPhysicallyInstalledSystemMemory.restype = wt.BOOL
    kernel.GetCurrentProcess.restype = wt.HANDLE
    kernel.K32GetProcessMemoryInfo.argtypes = [wt.HANDLE, ct.POINTER(_Counters), wt.DWORD]
    kernel.K32GetProcessMemoryInfo.restype = wt.BOOL
    return kernel


@lru_cache(maxsize=1)
def installed_bytes() -> int:
    read = _kernel().GetPhysicallyInstalledSystemMemory
    kib = ct.c_ulonglong()
    if not read(ct.byref(kib)) or not kib.value:
        raise OSError("RAM instalada indisponível")
    return kib.value * 1024


def measure() -> Usage:
    kernel = _kernel()
    read = kernel.K32GetProcessMemoryInfo
    data = _Counters()
    data.size = ct.sizeof(data)
    if not read(kernel.GetCurrentProcess(), ct.byref(data), data.size):
        raise OSError("RAM do processo indisponível")
    return Usage(data.resident, installed_bytes())


class Monitor(ttk.Frame):
    def __init__(self, parent: tk.Misc, release_idle: Callable[[], None]) -> None:
        super().__init__(parent)
        self.release_idle = release_idle
        self.enabled = tk.BooleanVar(self, False)
        self.timer: str | None = None
        self.generation = 0
        ttk.Checkbutton(self, text="Monitorar RAM da Nully", variable=self.enabled,
                        command=self.toggle).pack(side="left")
        self.indicator = ttk.Label(self)
        self.indicator.pack(side="left", padx=6)
        self.bind("<Destroy>", self._destroy)

    def _destroy(self, event: tk.Event) -> None:
        if event.widget is self:
            self._stop()

    def _stop(self) -> None:
        self.generation += 1
        if self.timer is not None:
            self.after_cancel(self.timer)
            self.timer = None

    def toggle(self) -> None:
        self._stop()
        self.indicator.configure(text="")
        if self.enabled.get():
            self._sample()

    def _sample(self) -> None:
        generation = self.generation
        result: Usage | None = None

        def read() -> None:
            nonlocal result
            try:
                result = measure()
            except (OSError, AttributeError):
                result = None

        def display() -> None:
            if generation != self.generation:
                return
            if worker.is_alive():
                self.timer = self.after(50, display)
                return
            self.timer = self.after(15000, self._sample)
            if result is None:
                self.indicator.configure(text="RAM indisponível", foreground="")
                return
            self.indicator.configure(text=result.label(), foreground="#ad2900" if result.high else "")
            if result.high:
                self.release_idle()

        worker = Thread(target=read, daemon=True)
        worker.start()
        self.timer = self.after(50, display)
