from chatbot.themes import THEME_LIGHT, THEME_DARK, inverse

def test_theme_keys_exist():
    for th in (THEME_LIGHT, THEME_DARK):
        assert th.bg and th.fg and th.entry_bg and th.entry_fg
        assert th.text_bg and th.text_fg and th.accent

def test_inverse_switch():
    assert inverse(THEME_LIGHT).name == "dark"
    assert inverse(THEME_DARK).name == "light"

def test_light_and_dark_differ_colors():
    assert THEME_LIGHT.bg != THEME_DARK.bg
    assert THEME_LIGHT.fg != THEME_DARK.fg
