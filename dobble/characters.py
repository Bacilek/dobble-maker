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


# Anglický hledací dotaz pro každou postavu (jen pro odkazy na vyhledávání, nic se nestahuje)
SEARCH_TERMS = {
    "Harry": "Harry Potter", "Voldemort": "Lord Voldemort", "Brumbál": "Albus Dumbledore",
    "Hermiona": "Hermione Granger", "Ron": "Ron Weasley", "Hagrid": "Rubeus Hagrid",
    "Severus": "Severus Snape", "Dobby": "Dobby house elf Harry Potter",
    "Rumi": "Rumi KPop Demon Hunters", "Mira": "Mira KPop Demon Hunters", "Zoey": "Zoey KPop Demon Hunters",
    "Jinu": "Jinu KPop Demon Hunters", "Gwi-Ma": "Gwi-Ma KPop Demon Hunters", "Celine": "Celine KPop Demon Hunters",
    "Elsa": "Elsa Frozen", "Anna": "Anna Frozen", "Olaf": "Olaf Frozen", "Kristoff": "Kristoff Frozen",
    "Sven": "Sven reindeer Frozen", "Hans": "Prince Hans Frozen",
    "Lišaj": "Hawk Moth Miraculous", "Beruška": "Ladybug Miraculous", "Černý kocour": "Cat Noir Miraculous",
    "Wednesday": "Wednesday Addams Netflix", "Enid": "Enid Sinclair Wednesday", "Thing": "Thing hand Wednesday",
    "Morticia": "Morticia Addams Wednesday", "Gomez": "Gomez Addams Wednesday", "Pugsley": "Pugsley Addams Wednesday",
    "Fester": "Uncle Fester Wednesday", "Xavier": "Xavier Thorpe Wednesday",
}


# Alternativní názvy souborů pro hromadný import (slug label -> další varianty názvu).
ALIASES = {
    "harry": ["harry-potter", "potter"],
    "voldemort": ["lord-voldemort", "tom-riddle"],
    "brumbal": ["dumbledore", "albus-dumbledore", "albus"],
    "hermiona": ["hermione", "hermione-granger", "granger"],
    "ron": ["ron-weasley", "weasley"],
    "hagrid": ["rubeus-hagrid"],
    "severus": ["snape", "severus-snape", "kratochvil"],
    "dobby": [],
    "lisaj": ["hawk-moth", "hawkmoth", "papillon", "lisaj-hawk-moth"],
    "beruska": ["ladybug", "marinette", "miraculous-ladybug"],
    "cerny-kocour": ["cat-noir", "chat-noir", "catnoir", "adrien", "kocour"],
    "wednesday": ["wednesday-addams", "addams"],
    "morticia": ["morticia-addams"],
    "gomez": ["gomez-addams"],
    "pugsley": ["pugsley-addams"],
    "fester": ["uncle-fester", "fester-addams"],
    "xavier": ["xavier-thorpe"],
    "gwi-ma": ["gwima", "gwi-ma-demon-king", "demon-king"],
    "celine": ["celine-kpop"],
}
