"""Témata postav pro zástupné dlaždice (barevný kruh + emoji + jméno).

Nejde o oficiální grafiku: oficiální obrázky postav nejsou součástí projektu.
Dlaždice slouží k náhledu rozložení; skutečné obrázky lze kdykoli nahrát místo nich.
"""

# název tématu -> (barva kruhu RGB, [(jméno, emoji)])
THEMES = {
    "Harry Potter": ((122, 28, 28), [
        ("Harry", "⚡"), ("Voldemort", "🐍"), ("Brumbál", "🧙"), ("Hermiona", "📚"),
        ("Ron", "🐀"), ("Hagrid", "🐉"), ("Severus", "🧪"), ("Dobby", "🧦")]),
    "KPop Demon Hunters": ((176, 38, 168), [
        ("Rumi", "🎤"), ("Mira", "🗡"), ("Zoey", "🎧"), ("Jinu", "😈"), ("Gwi-Ma", "👹"), ("Celine", "🎶")]),
    "Frozen": ((30, 70, 140), [
        ("Elsa", "❄️"), ("Anna", "👑"), ("Olaf", "⛄"), ("Kristoff", "🧊"), ("Sven", "🦌"), ("Hans", "🤴")]),
    "Miraculous": ((200, 40, 60), [
        ("Lišaj", "🦋"), ("Beruška", "🐞"), ("Černý kocour", "🐱")]),
    "Wednesday": ((48, 48, 58), [
        ("Wednesday", "🖤"), ("Enid", "🐺"), ("Thing", "✋"), ("Morticia", "🥀"),
        ("Gomez", "🎩"), ("Pugsley", "💣"), ("Fester", "💡"), ("Xavier", "🎨")]),
}


def all_items(names=None):
    for theme, (color, items) in THEMES.items():
        if names and theme not in names:
            continue
        for label, emoji in items:
            yield theme, color, label, emoji
