"""Ícone Win32 com janela auxiliar processada pelo loop de eventos do Tk."""

import ctypes as c
from ctypes import wintypes as w
from typing import Any


class NotifyData(c.Structure):
    _fields_ = [
        ("size", w.DWORD), ("window", w.HWND), ("id", w.UINT),
        ("flags", w.UINT), ("message", w.UINT), ("icon", w.HICON),
        ("tip", w.WCHAR * 128), ("state", w.DWORD), ("mask", w.DWORD),
        ("info", w.WCHAR * 256), ("version", w.UINT), ("title", w.WCHAR * 64),
        ("info_flags", w.DWORD), ("guid", c.c_byte * 16), ("balloon", w.HICON),
    ]


def _api(library: str, name: str, result: Any, *args: Any) -> Any:
    function = getattr(c.WinDLL(library, use_last_error=True), name)
    function.restype, function.argtypes = result, args
    return function


_callback = c.WINFUNCTYPE(c.c_ssize_t, w.HWND, w.UINT, w.WPARAM, w.LPARAM,
                         c.c_size_t, c.c_size_t)
_create = _api("user32", "CreateWindowExW", w.HWND, w.DWORD, w.LPCWSTR, w.LPCWSTR,
               w.DWORD, c.c_int, c.c_int, c.c_int, c.c_int, w.HWND, w.HMENU, w.HINSTANCE, c.c_void_p)
_destroy = _api("user32", "DestroyWindow", w.BOOL, w.HWND)
_register = _api("user32", "RegisterWindowMessageW", w.UINT, w.LPCWSTR)
_attach = _api("comctl32", "SetWindowSubclass", w.BOOL, w.HWND, _callback, c.c_size_t, c.c_size_t)
_default = _api("comctl32", "DefSubclassProc", c.c_ssize_t, w.HWND, w.UINT, w.WPARAM, w.LPARAM)
_notify = _api("shell32", "Shell_NotifyIconW", w.BOOL, w.DWORD, c.POINTER(NotifyData))
_icon = _api("user32", "CreateIcon", w.HICON, w.HINSTANCE, c.c_int, c.c_int,
             w.BYTE, w.BYTE, c.c_void_p, c.c_void_p)
_free_icon = _api("user32", "DestroyIcon", w.BOOL, w.HICON)
_popup = _api("user32", "CreatePopupMenu", w.HMENU)
_append = _api("user32", "AppendMenuW", w.BOOL, w.HMENU, w.UINT, c.c_size_t, w.LPCWSTR)
_free_menu = _api("user32", "DestroyMenu", w.BOOL, w.HMENU)
_cursor = _api("user32", "GetCursorPos", w.BOOL, c.POINTER(w.POINT))
_foreground = _api("user32", "SetForegroundWindow", w.BOOL, w.HWND)
_track = _api("user32", "TrackPopupMenu", w.UINT, w.HMENU, w.UINT, c.c_int,
              c.c_int, c.c_int, w.HWND, c.c_void_p)
_post = _api("user32", "PostMessageW", w.BOOL, w.HWND, w.UINT, w.WPARAM, w.LPARAM)

TRAY_MESSAGE = 0x8001
LEFT_UP, RIGHT_UP = 0x0202, 0x0205
NIM_ADD, NIM_DELETE = 0, 2


def _make_icon() -> int:
    # Bitmap BGRA de baixo para cima, com um N branco em fundo azul.
    pixels = (c.c_uint32 * 1024)()
    for y in range(32):
        for x in range(32):
            letter = 6 <= y <= 25 and (6 <= x <= 10 or 21 <= x <= 25 or abs(x - y) <= 2)
            pixels[32 * (31 - y) + x] = 0xFFFFFFFF if letter else 0xFF1258B5
    return _icon(None, 32, 32, 1, 32, (w.BYTE * 128)(), pixels)


class WindowsIcon:
    def __init__(self) -> None:
        self.action = ""
        self.data = NotifyData()
        self.data.size = c.sizeof(NotifyData)
        self.data.id = 1
        self.data.flags = 7  # NIF_MESSAGE | NIF_ICON | NIF_TIP
        self.data.message = TRAY_MESSAGE
        self.data.tip = "Nully — Abrir ou sair"
        self.restart = _register("TaskbarCreated")
        self.callback = _callback(self._receive)
        self.registered = False
        try:
            self.data.window = _create(0, "STATIC", "Nully", 0, 0, 0, 0, 0, None, None, None, None)
            self.data.icon = _make_icon()
            if not (self.restart and self.data.window and self.data.icon
                    and _attach(self.data.window, self.callback, 1, 0)
                    and _notify(NIM_ADD, c.byref(self.data))):
                raise c.WinError(c.get_last_error())
            self.registered = True
        finally:
            if not self.registered:
                self.close()

    def _receive(self, hwnd: int, msg: int, wp: int, lp: int, uid: int, data: int) -> int:
        if msg in (self.restart, 0x0010):  # TaskbarCreated ou WM_CLOSE da janela auxiliar
            self.action = "open"
            return 0
        if msg == TRAY_MESSAGE and wp == self.data.id:
            if lp == LEFT_UP:
                self.action = "open"
            elif lp == RIGHT_UP:
                self._menu(hwnd)
            return 0
        return _default(hwnd, msg, wp, lp)

    def _menu(self, hwnd: int) -> None:
        point = w.POINT()
        menu = _popup()
        try:
            if not (menu and _cursor(c.byref(point)) and _append(menu, 0, 1, "Abrir Nully")
                    and _append(menu, 0, 2, "Sair")):
                self.action = "open"
                return
            _foreground(hwnd)
            # TPM_RETURNCMD | TPM_RIGHTBUTTON
            command = _track(menu, 0x102, point.x, point.y, 0, hwnd, None)
            _post(hwnd, 0, 0, 0)
            if command:
                self.action = "exit" if command == 2 else "open"
        finally:
            if menu:
                _free_menu(menu)

    def close(self) -> None:
        if self.registered:
            _notify(NIM_DELETE, c.byref(self.data))
            self.registered = False
        if self.data.window:
            _destroy(self.data.window)
            self.data.window = None
        if self.data.icon:
            _free_icon(self.data.icon)
            self.data.icon = None
