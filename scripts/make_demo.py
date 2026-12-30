# Python · make_demo.py · PagesX 0.4 · Python 3.12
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


def demo():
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

    line("П У Т Е В Ы Е   З А М Е Т К И      /      0 1", 9, "207C7A", True)
    line("На краю Исландии", 35, "172D3A", True)
    line("Южный берег    ·    63°25′ с. ш.    ·    Сентябрь", 11, "66798A")
    from pages.api import append_attachment_run
    from pages.pictures import _set_logical_size
    from pages.text import add_object_reference

    n = utf16_length(d._text)
    d._replace_text(n, n, "\n\ufffc")
    append_attachment_run(d._storage, n + 1, 44986690)
    add_object_reference(d._storage.info, 44986690)
    d.inline_shapes[0].replace("coast.png")
    _set_logical_size(d._package.objects()[44986547].message, 456, 195.43)
    line("Маяк у мыса Дирхоулаэй. Вечер первого дня.", 10, "72819B", False, True)
    line("Дорога к океану", 21, "172D3A", True)
    line(
        "С кольцевой дороги маяк кажется белой точкой. Мы сворачиваем к морю, и через десять минут асфальт кончается. Под колёсами шуршит чёрный гравий. Ветер с Атлантики прижимает траву к земле."
    )
    line(
        "За последним поворотом открывается берег. Здесь хорошо видно, как волна за волной рисует на чёрном песке тонкую белую линию."
    )
    line("Утро в Вике", 21, "172D3A", True)
    line(
        "К рассвету дождь стих. На столе у окна остывает кофе, а на карте уже отмечен следующий отрезок пути."
    )
    line(
        "К вечеру приезжаем к ледниковой лагуне. В сутолоке льдин вдруг становится тихо. Мы глушим мотор и спускаемся к воде."
    )
    line("Северное сияние", 21, "172D3A", True)
    d.add_picture("aurora.png", width=456, height=195.43)
    line("Ледниковая лагуна Йёкюльсаурлоун. Полночь.", 10, "72819B", False, True)
    line(
        "По тёмному небу тянется бледная полоса. Пока мы ищем в рюкзаке штатив, она раскрывается зелёным веером. В воде появляется второй, до того яркий, что на секунду теряешь линию горизонта."
    )
    d.save("Iceland.pages")


if __name__ == "__main__":
    from pagesx import start

    app = start()
    demo()
    from document import Paper
    from engine import Book

    p = Path("Iceland.pages")
    b = Book(p).read()
    paper = Paper()
    paper.fill(b)
    assert len(b.media) >= 2
    p.write_bytes(paper.pages())
