# Python · make_demo.py · PagesX 1.2 · Python 3.12
import sys, os
from pathlib import Path

src = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(src))
os.chdir(src / "assets")
from pages import Document
from pages.text import utf16_length
from pages.stylesheet import CharacterProperties, RGBColor
from pathlib import Path
from PySide6.QtWidgets import QApplication


PHRASES = {
    "ru": [
        "П У Т Е В Ы Е   З А М Е Т К И      /      0 1",
        "На краю Исландии",
        "Южный берег    ·    63°25′ с. ш.    ·    Сентябрь",
        "Маяк у мыса Дирхоулаэй. Вечер первого дня.",
        "Дорога к океану",
        "С кольцевой дороги маяк кажется белой точкой. Мы сворачиваем к морю, и через десять минут асфальт кончается. Под колёсами шуршит чёрный гравий. Ветер с Атлантики прижимает траву к земле.",
        "За последним поворотом открывается берег. Здесь хорошо видно, как волна за волной рисует на чёрном песке тонкую белую линию.",
        "Утро в Вике",
        "К рассвету дождь стих. На столе у окна остывает кофе, а на карте уже отмечен следующий отрезок пути.",
        "К вечеру приезжаем к ледниковой лагуне. В сутолоке льдин вдруг становится тихо. Мы глушим мотор и спускаемся к воде.",
        "Северное сияние",
        "Ледниковая лагуна Йёкюльсаурлоун. Полночь.",
        "По тёмному небу тянется бледная полоса. Пока мы ищем в рюкзаке штатив, она раскрывается зелёным веером. В воде появляется второй, до того яркий, что на секунду теряешь линию горизонта.",
    ],
    "en": [
        "T R A V E L   N O T E S      /      0 1",
        "On the Edge of Iceland",
        "South coast    ·    63°25′ N    ·    September",
        "The lighthouse at Dyrhólaey, just before sunset.",
        "The road to the sea",
        "From the Ring Road the lighthouse is a speck of white. We turn toward the sea. Ten minutes later the asphalt runs out and black gravel rattles under the tires. The Atlantic wind flattens the grass.",
        "One last bend brings the coast into view. Each wave draws a fine white line across the black sand.",
        "Morning in Vík",
        "The rain lets up at dawn. Coffee cools on the windowsill as we trace the next stretch of road on our map.",
        "At dusk we reach the glacier lagoon. Ice crowds the water. We turn off the engine and walk down to the shore.",
        "The northern lights",
        "Jökulsárlón glacier lagoon, midnight.",
        "A pale streak crosses the sky. By the time we find the tripod in our pack, it has opened into a green fan. A second fan glows in the water, so bright that for a moment the horizon disappears.",
    ],
}


def demo(language="ru"):
    phrases = PHRASES[language]
    d = Document()

    def line(s, size=12, color="30394C", bold=False, italic=False):
        start = utf16_length(d._text)
        if start:
            d._replace_text(start, start, "\n")
            start += 1
        d._replace_text(start, start, s)
        if s:
            d._apply_properties(
                start,
                start + utf16_length(s),
                CharacterProperties(
                    font_size=size,
                    color=RGBColor(*bytes.fromhex(color)),
                    bold=bold,
                    italic=italic,
                ),
            )

    line(phrases[0], 9, "207C7A", True)
    line(phrases[1], 35, "172D3A", True)
    line(phrases[2], 11, "66798A")
    from pages.api import append_attachment_run
    from pages.pictures import _set_logical_size
    from pages.text import add_object_reference

    n = utf16_length(d._text)
    d._replace_text(n, n, "\n\ufffc")
    append_attachment_run(d._storage, n + 1, 44986690)
    add_object_reference(d._storage.info, 44986690)
    d.inline_shapes[0].replace("coast.png")
    _set_logical_size(d._package.objects()[44986547].message, 456, 195.43)
    line(phrases[3], 10, "72819B", False, True)
    line(phrases[4], 21, "172D3A", True)
    line(phrases[5])
    line(phrases[6])
    line(phrases[7], 21, "172D3A", True)
    line(phrases[8])
    line(phrases[9])
    line(phrases[10], 21, "172D3A", True)
    d.add_picture("aurora.png", width=456, height=195.43)
    line(phrases[11], 10, "72819B", False, True)
    line(phrases[12])
    target = Path("en/Iceland.pages" if language == "en" else "Iceland.pages")
    target.parent.mkdir(exist_ok=True)
    d.save(str(target))
    return target


if __name__ == "__main__":
    from pagesx import start

    app = start()
    from document import Paper
    from engine import Book

    for language in sys.argv[1:] or ["ru", "en"]:
        p = demo(language)
        b = Book(p).read()
        paper = Paper()
        paper.fill(b)
        assert len(b.media) >= 2
        p.write_bytes(paper.pages())
