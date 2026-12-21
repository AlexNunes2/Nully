import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nully import tray


class TrayTests(unittest.TestCase):
    def setUp(self) -> None:
        self.window = Mock()
        self.window.grab_current.return_value = None
        self.busy = Mock(return_value=False)
        self.cancel = Mock()
        self.shutdown = Mock()
        self.status = Mock()
        self.tray = tray.Tray(self.window, self.status, self.busy, self.cancel, self.shutdown)
        factory = patch.object(tray, "create_icon")
        self.create = factory.start()
        self.addCleanup(factory.stop)
        self.icon = self.create.return_value
        self.icon.action = ""

    def tick(self) -> None:
        self.window.after.call_args.args[1]()

    def test_wait_for_audio_then_restore(self) -> None:
        self.busy.return_value = True
        self.tray.hide()
        self.tray.hide()
        self.tick()
        self.cancel.assert_called_once()
        self.assertFalse(self.tray.visible)
        self.window.withdraw.assert_not_called()
        self.create.assert_not_called()
        self.busy.return_value = False
        self.tick()
        self.window.withdraw.assert_called_once()
        self.assertFalse(self.tray.visible)
        self.icon.action = "open"
        self.tick()
        self.icon.close.assert_called_once()
        self.window.deiconify.assert_called_once()
        self.assertTrue(self.tray.visible)
        self.shutdown.assert_not_called()

    def test_no_icon_keeps_window_available(self) -> None:
        self.create.side_effect = OSError()
        self.tray.hide()
        self.window.withdraw.assert_not_called()
        self.assertTrue(self.tray.visible)
        self.assertIn("Sair", self.status.set.call_args.args[0])

    def test_modal_dialog_prevents_hide(self) -> None:
        self.window.grab_current.return_value = Mock()
        self.tray.hide()
        self.create.assert_not_called()
        self.assertTrue(self.tray.visible)

    def test_exit_from_menu_once(self) -> None:
        self.tray.hide()
        self.icon.action = "exit"
        self.tick()
        self.tray.exit()
        self.shutdown.assert_called_once()
        self.icon.close.assert_called_once()
        self.window.deiconify.assert_not_called()

    def test_exit_during_cancellation(self) -> None:
        self.busy.return_value = True
        self.tray.hide()
        self.tray.exit()
        self.shutdown.assert_called_once()
        self.window.after_cancel.assert_called_once()
        self.create.assert_not_called()


@unittest.skipUnless(sys.platform == "win32", "Integração Win32")
class WindowsTrayTests(unittest.TestCase):
    def test_native_lifecycle(self) -> None:
        from nully import windows_tray as native

        window = tray.tk.Tk()
        window.withdraw()
        self.addCleanup(window.destroy)
        shutdown = Mock()
        controller = tray.Tray(window, tray.tk.StringVar(window), lambda: False, Mock(), shutdown)
        self.addCleanup(controller.exit)
        with patch.object(native, "_notify", return_value=True), patch.object(
            native, "_track", return_value=2
        ), patch.object(native, "_foreground"):
            for event in ("click", "restart", "exit"):
                controller.hide()
                icon = controller.icon
                self.assertIsInstance(icon, native.WindowsIcon)
                message = icon.restart if event == "restart" else native.TRAY_MESSAGE
                button = native.RIGHT_UP if event == "exit" else native.LEFT_UP
                self.assertTrue(native._post(icon.data.window, message, 1, button))
                window.after(200, window.quit)
                window.mainloop()
                self.assertIsNone(controller.icon)
                self.assertFalse(icon.registered)
                self.assertIsNone(icon.data.window)
                self.assertIsNone(icon.data.icon)
                self.assertEqual(controller.visible, event != "exit")
            shutdown.assert_called_once()
