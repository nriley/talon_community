app: putty
app: citrix_desktop_mac
-
settings():
    user.selected_text_timeout = 0.5

session menu: user.putty_menu()

session new:
    user.putty_menu("w")

session (duplicate | dupe):
    user.putty_menu("d")

session saved:
    user.putty_menu("v")

session reset:
    user.putty_menu("t")

session clear:
    user.putty_menu("t")
    sleep(200ms)
    user.putty_menu("l")

session copy:
    user.putty_menu("o")

session restart:
    user.putty_menu("r")
