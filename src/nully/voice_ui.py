"""Painel Tk: worker único, mensagens em fila e nenhuma captura automática."""

from __future__ import annotations

import queue
import tkinter as tk
from threading import Event, Thread
from tkinter import messagebox, ttk
from typing import Callable

from .voice import Cancelled, CapturePolicy, VoiceError, VoiceService


class VoicePanel(ttk.Frame):
    def __init__(self, parent, *, deliver: Callable[[str], None], can_record: Callable[[], bool],
                 service=None, disabled: bool = False):
        super().__init__(parent)
        self.service = service if service is not None else VoiceService()
        self.deliver = deliver
        self.can_record = can_record
        self.busy = False
        self.state = "idle"
        self.closed = False
        self.disabled = disabled
        self.devices = []
        self.selection_before_refresh = None
        self.first_listing = True
        self.events = queue.Queue()
        self.stop_event = Event()
        self.cancel_event = Event()
        self.worker = None
        self.status = tk.StringVar(value="Microfone desligado.")
        if disabled:
            self.status.set("Edição portátil básica: somente entrada por texto. Leitura por voz disponível.")
            ttk.Label(self, textvariable=self.status).pack(anchor="w")
            self.bind("<Destroy>", lambda event: self.close() if event.widget is self else None)
            return
        self.device_box = ttk.Combobox(self, state="readonly", width=40)
        self.device_box.grid(row=0, column=0, columnspan=2, sticky="ew")
        self.refresh_button = ttk.Button(self, text="Atualizar microfones", command=self.refresh)
        self.refresh_button.grid(row=0, column=2)
        self.prepare_button = ttk.Button(self, text="Preparar modelo", command=self.prepare)
        self.prepare_button.grid(row=0, column=3)
        self.start_button = ttk.Button(self, text="Iniciar captura", command=self.start)
        self.start_button.grid(row=1, column=0)
        self.stop_button = ttk.Button(self, text="Parar e transcrever", command=self.stop, state="disabled")
        self.stop_button.grid(row=1, column=1)
        self.cancel_button = ttk.Button(self, text="Cancelar áudio", command=self.cancel, state="disabled")
        self.cancel_button.grid(row=1, column=2)
        self.wake_button = ttk.Button(self, text="Escutar “Nully” (10 s)",
                                      command=lambda: self.start(activation=True))
        self.wake_button.grid(row=1, column=3)
        self.indicator = ttk.Label(self, textvariable=self.status, wraplength=730)
        self.indicator.grid(row=2, column=0, columnspan=4, sticky="w")
        self.columnconfigure(0, weight=1)
        self.poll_id = self.after(80, self._poll)
        self.bind("<Destroy>", lambda event: self.close() if event.widget is self else None)
        self.startup_id = self.after_idle(self.refresh)

    def _launch(self, state: str, work: Callable):
        if self.busy or self.closed or self.disabled:
            return
        self.busy = True
        self.state = state
        self.stop_event.clear()
        self.cancel_event.clear()
        self._buttons()
        events = self.events

        def run():
            try:
                events.put(("result", (state, work())))
            except Cancelled:
                events.put(("cancelled", None))
            except VoiceError as exc:
                events.put(("error", str(exc)))
            except Exception:
                events.put(("error", "Operação de voz falhou. Verifique o dispositivo e as dependências."))

        self.worker = Thread(target=run, daemon=True)
        self.worker.start()

    def _buttons(self):
        for button in (self.refresh_button, self.prepare_button, self.start_button, self.wake_button):
            button.configure(state="disabled" if self.busy else "normal")
        self.device_box.configure(state="disabled" if self.busy else "readonly")
        self.stop_button.configure(state="normal" if self.state in ("starting", "recording") else "disabled")
        self.cancel_button.configure(state="normal" if self.busy and self.state != "download" else "disabled")

    def release_idle_model(self) -> None:
        if not self.closed and not self.busy and self.service.model_loaded:
            self._launch("release", self.service.release_model)

    def refresh(self):
        if self.busy or self.disabled:
            return
        index = self.device_box.current()
        self.selection_before_refresh = self.devices[index] if 0 <= index < len(self.devices) else None
        self.status.set("Listando entradas; microfone desligado…")
        self._launch("devices", self.service.list_microphones)

    def prepare(self):
        if self.busy or self.disabled:
            return
        if not messagebox.askyesno(
            "Baixar modelo local",
            "Baixar Whisper small (aproximadamente 500 MB) do Hugging Face? "
            "O modelo ficará nos dados locais da Nully. Nenhum áudio ou texto será enviado. "
            "Depois do download, a transcrição funciona offline.", parent=self,
        ):
            return
        self.status.set("Baixando modelo; microfone desligado. Aguarde a conclusão…")
        self._launch("download", self.service.prepare_model)

    def start(self, *, activation: bool = False) -> None:
        if self.busy or self.closed or self.disabled:
            return
        if not self.can_record():
            self.status.set("Aguarde a resposta e a leitura da Nully antes de capturar.")
            return
        index = self.device_box.current()
        if index < 0 or index >= len(self.devices):
            self.status.set("Atualize a lista e selecione um microfone.")
            return
        device = self.devices[index].index
        self.status.set("Abrindo microfone…")
        service = self.service
        stop, cancel, events = self.stop_event, self.cancel_event, self.events

        def work():
            if activation:
                sample = service.capture(
                    device, stop, cancel, lambda _: events.put(("state", "listening")),
                    policy=CapturePolicy(max_seconds=10, initial_silence=10, trailing_silence=0.8),
                )
                if cancel.is_set():
                    raise Cancelled()
                events.put(("state", "checking"))
                matched = service.recognizes_name(sample, cancel)
                del sample
                if cancel.is_set():
                    raise Cancelled()
                if not matched:
                    raise VoiceError("Nome não reconhecido. Microfone desligado. Tente dizer apenas “Nully”.")
            audio = service.capture(
                device, stop, cancel,
                lambda state: events.put(("state", state)),
            )
            if cancel.is_set():
                raise Cancelled()
            events.put(("state", "transcribing"))
            try:
                return service.transcribe(audio, cancel)
            finally:
                del audio

        self._launch("arming" if activation else "starting", work)

    def stop(self):
        if self.state in ("starting", "recording"):
            self.stop_event.set()
            self.status.set("Encerrando captura para transcrever…")

    def cancel(self):
        if self.busy and self.state != "download":
            self.cancel_event.set()
            self.stop_event.set()
            self.status.set("Cancelando; o resultado será descartado…")

    def _poll(self):
        if self.closed:
            return
        while True:
            try:
                event, value = self.events.get_nowait()
            except queue.Empty:
                break
            if event == "state":
                self.state = value
                if not self.cancel_event.is_set():
                    self.status.set({
                        "listening": "● ESCUTANDO por até 10 s — diga apenas “Nully” e aguarde GRAVANDO.",
                        "checking": "Microfone desligado. Verificando o nome localmente…",
                        "recording": "● GRAVANDO — máximo 30 s; parada após silêncio. Áudio somente em memória.",
                        "transcribing": "Microfone desligado. Transcrevendo localmente…",
                    }[value])
                self.indicator.configure(foreground="#b00020" if value in ("recording", "listening") else "")
            else:
                operation_failed = self.cancel_event.is_set() or event in ("cancelled", "error")
                if self.state == "devices" and operation_failed:
                    self.devices = []
                    self.device_box.configure(values=[])
                    self.device_box.set("")
                self.busy = False
                self.state = "idle"
                self.indicator.configure(foreground="")
                if self.cancel_event.is_set() or event == "cancelled":
                    self.status.set("Áudio cancelado; microfone desligado.")
                elif event == "error":
                    self.status.set(value)
                else:
                    operation, result = value
                    if operation == "devices":
                        self.devices = result
                        self.device_box.configure(values=[
                            f"{d.index}: {'[Padrão] ' if d.is_default else ''}{d.name}" for d in result
                        ])
                        self.device_box.set("")
                        if self.selection_before_refresh in result:
                            self.device_box.current(result.index(self.selection_before_refresh))
                        elif result and self.first_listing:
                            for position, device in enumerate(result):
                                if device.is_default:
                                    self.device_box.current(position)
                                    break
                        if result:
                            self.first_listing = False
                        if not result:
                            self.status.set("Nenhuma entrada compatível encontrada. Confira as conexões e permissões do Windows.")
                        elif self.device_box.current() < 0:
                            self.status.set("Selecione uma entrada compatível antes de iniciar a captura.")
                        else:
                            self.status.set("Microfone desligado. Clique em Iniciar captura para falar.")
                    elif operation == "release":
                        self.status.set("Modelo de voz descarregado para reduzir o uso de RAM.")
                    elif operation == "download":
                        self.status.set("Modelo disponível. A transcrição pode funcionar offline.")
                    elif result:
                        self.deliver(result)
                        self.status.set("Transcrição adicionada ao pedido. Revise e clique em Perguntar à Nully.")
                    else:
                        self.status.set("Nenhuma fala detectada. Confira o microfone e tente novamente.")
            self._buttons()
        self.poll_id = self.after(80, self._poll)

    def close(self):
        if self.closed:
            return
        self.closed = True
        self.stop_event.set()
        self.cancel_event.set()
        if self.disabled:
            return
        self.after_cancel(self.poll_id)
        self.after_cancel(self.startup_id)
