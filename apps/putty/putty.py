from talon import Context, Module, actions, app, clip, settings, ui

mod = Module()
ctx = Context()
ctx_configuration = Context()

mod.apps.putty = r"""
os: windows
and app.exe: /putty\.exe/i
"""

mod.apps.putty_configuration = """
app: putty
and win.class: PuTTYConfigBox
"""

# intentionally includes os so it's more specific than edit_win
ctx.matches = """
os: windows
app: putty
"""

ctx_configuration.matches = """
app: putty_configuration
"""

mod.list("putty_session", "PuTTY saved sessions")

WM_SYSCOMMAND = 0x112
# Mapping of menu shortcuts in PuTTY session menu to wParam
SHORTCUT_COMMAND = dict(  # noqa: C408
    e=0x0010,  # IDM_SHOWLOG
    w=0x0020,  # IDM_NEWSESS
    d=0x0030,  # IDM_DUPSESS
    r=0x0040,  # IDM_RESTART
    g=0x0050,  # IDM_RECONF
    l=0x0060,  # IDM_CLRSB
    t=0x0070,  # IDM_RESET
    h=0x0140,  # IDM_HELP
    a=0x0150,  # IDM_ABOUT
    # v=0x0160,  # IDM_SAVEDSESS requires lParam between IDM_SAVED_MIN (0x1000) and IDM_SAVED_MAX (0x5000) by MENU_SAVED_STEP (16)
    o=0x0170,  # IDM_COPYALL
    f=0x0180,  # IDM_FULLSCREEN
)


@ctx.action_class("edit")
class EditActions:
    def paste():
        if app.platform == "windows":
            actions.user.putty_syscommand(0x190)  # IDM_PASTE
            return

        actions.key("shift-insert")


@mod.action_class
class Actions:
    def putty_menu(shortcut: str | None):
        """Open the PuTTY system menu and (optionally) select a menu item via its single-character shortcut. If running on Windows, uses WM_SYSCOMMAND instead where possible."""

    def putty_open_session(putty_session: str):
        """Open the named PuTTY session"""

    def putty_syscommand(wParam: int, lParam: int | None):
        """Send a WM_SYSCOMMAND to the frontmost PuTTY window"""

    def putty_session_contents() -> str:
        """Return the PuTTY session contents"""


@ctx.action_class("user")
class UserActions:
    def putty_menu(shortcut=None):
        if app.platform == "windows" and (command := SHORTCUT_COMMAND.get(shortcut)):
            actions.user.putty_syscommand(command)
            return

        # Assumes Window > Behaviour > System menu appears on ALT-Space is set
        actions.key("alt-space")
        actions.insert(shortcut)

    def putty_syscommand(wParam, lParam=None):
        import ctypes

        hwnd = ui.active_window().id
        if lParam is None:
            lParam = 0
        ctypes.windll.user32.PostMessageA(hwnd, WM_SYSCOMMAND, wParam, lParam)

    def putty_session_contents():
        timeout = settings.get("user.selected_text_timeout")
        with clip.capture(timeout) as s:
            actions.user.putty_menu("o")
            actions.sleep(1)
        try:
            return s.text()
        except clip.NoChange:
            return ""


@ctx_configuration.action_class("user")
class ConfigurationUserActions:
    def putty_open_session(putty_session: str):
        actions.key("alt-e")
        actions.insert(putty_session)
        actions.key("alt-l alt-o")


def ready():
    import winreg
    from urllib.parse import unquote

    hkcu = winreg.ConnectRegistry(None, winreg.HKEY_CURRENT_USER)
    sessions_key = winreg.OpenKey(hkcu, r"SOFTWARE\SimonTatham\PuTTY\Sessions")
    sessions = []
    index = 0
    while True:
        try:
            sessions.append(unquote(winreg.EnumKey(sessions_key, index)))
            index += 1
        except OSError:
            break

    ctx.lists["user.putty_session"] = actions.user.create_spoken_forms_from_list(
        sessions
    )


if app.platform == "windows":
    app.register("ready", ready)
