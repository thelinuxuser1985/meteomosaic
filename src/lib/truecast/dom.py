"""Разбор HTML на стандартной библиотеке.

Сторонний пакет мог пропасть из системы, и виджет переставал обновляться. Методы названы и ведут себя как
в BeautifulSoup (нужная нам часть), кривая разметка чинится примерно как в libxml2."""
import re
from html.parser import HTMLParser


VOID_TAGS = frozenset("area base br col embed hr img input link meta param source track wbr".split())
SKIP_TEXT = frozenset(("script", "style", "template"))  # их содержимое — не текст страницы
_P_ENDS = "address blockquote center div dl fieldset form h1 h2 h3 h4 h5 h6 hr ol p pre table ul".split()
# открывающий тег -> какие незакрытые теги он закрывает (если они на вершине)
AUTO_CLOSE = {t: frozenset(("p",)) for t in _P_ENDS}
AUTO_CLOSE.update({
    "a": frozenset(("a",)), "li": frozenset(("li", "p")), "option": frozenset(("option",)),
    "dt": frozenset(("dt", "dd", "p")), "dd": frozenset(("dt", "dd", "p")),
    "td": frozenset(("td", "th", "p")), "th": frozenset(("td", "th", "p")), "tr": frozenset(("td", "th", "tr", "p")),
    "body": frozenset(("head",)),
})
for _t in ("thead", "tbody", "tfoot"):
    AUTO_CLOSE[_t] = frozenset(("td", "th", "tr", "thead", "tbody", "tfoot", "p"))
# закрывающий тег не может закрыть тег «важнее» себя: лишний </b> внутри div не закрывает div
TAG_RANK = {"p": 10, "div": 150, "td": 160, "th": 160, "tr": 170, "thead": 180, "tbody": 180, "tfoot": 180,
            "table": 190, "head": 200, "body": 200, "html": 220}
MAX_DEPTH = 500  # вложенность больше бывает только в испорченной странице


class Node:
    """Тег страницы: name, attrs, parent, children (теги и строки)."""
    __slots__ = ("name", "attrs", "parent", "children")

    def __init__(self, name, attrs, parent):
        self.name, self.attrs, self.parent, self.children = name, attrs, parent, []

    def get(self, key, default=None):
        return self.attrs.get(key, default)

    def __getitem__(self, key):
        return self.attrs[key]

    def _walk(self):
        """Все вложенные теги и строки по порядку."""
        stack = [iter(self.children)]
        while stack:
            for x in stack[-1]:
                yield x
                if isinstance(x, Node):
                    stack.append(iter(x.children))
                    break
            else:
                stack.pop()

    def _is(self, name, attrs):
        if name and self.name != name:
            return False
        for k, want in attrs.items():
            have = self.attrs.get(k)
            if have is None:
                return False
            if want is True:
                continue
            if k == "class":
                if want not in have:
                    return False
            elif not (have == want if isinstance(want, str) else want.search(have)):
                return False
        return True

    def _iter(self, name, recursive, class_, attrs):
        if class_:
            attrs["class"] = class_
        for x in self._walk() if recursive else self.children:
            if isinstance(x, Node) and x._is(name, attrs):
                yield x

    def find_all(self, name=None, recursive=True, class_=None, **attrs):
        """Значение атрибута: строка, регулярное выражение или True (атрибут есть); class_ — один из классов."""
        return list(self._iter(name, recursive, class_, attrs))

    def find(self, name=None, recursive=True, class_=None, **attrs):
        return next(self._iter(name, recursive, class_, attrs), None)

    def find_parent(self, name):
        p = self.parent
        while p is not None and p.name != name:
            p = p.parent
        return p

    def find_next_sibling(self):
        sib = self.parent.children if self.parent else []
        i = next((i for i, x in enumerate(sib) if x is self), len(sib))
        return next((x for x in sib[i + 1:] if isinstance(x, Node)), None)

    def select(self, css):
        """Простые селекторы: тег, #id, .класс, вложенность пробелом и «>»."""
        steps, child = [], False
        for part in css.split():
            if part == ">":
                child = True
                continue
            m = re.fullmatch(r"([a-z]\w*)?(?:#([\w-]+))?(?:\.([\w-]+))?", part)
            attrs = {k: v for k, v in (("id", m[2]), ("class", m[3])) if v}
            steps.append((child, m[1], attrs))
            child = False

        def fits(node, i):
            ch, name, attrs = steps[i]
            if not node._is(name, attrs):
                return False
            if i == 0:
                return True
            p = node.parent
            while p is not None:
                if fits(p, i - 1):
                    return True
                if ch:
                    return False
                p = p.parent
            return False

        return [x for x in self._walk() if isinstance(x, Node) and fits(x, len(steps) - 1)]

    def select_one(self, css):
        return next(iter(self.select(css)), None)

    def get_text(self, sep="", strip=False):
        parts = (x for x in self._walk() if isinstance(x, str))
        return sep.join([y for y in (x.strip() for x in parts) if y] if strip else parts)


class _TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("", {}, None)
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        stack = self.stack
        closes = AUTO_CLOSE.get(tag)
        while closes and stack[-1].name in closes:
            stack.pop()
        d = {}
        for k, v in attrs:
            d.setdefault(k, v or "")
        if "class" in d:
            d["class"] = d["class"].split()
        node = Node(tag, d, stack[-1])
        stack[-1].children.append(node)
        if tag not in VOID_TAGS and len(stack) < MAX_DEPTH:
            stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if self.stack[-1].name == tag and tag not in VOID_TAGS:
            self.stack.pop()

    def handle_endtag(self, tag):
        rank = TAG_RANK.get(tag, 100)
        for i in range(len(self.stack) - 1, 0, -1):
            name = self.stack[i].name
            if name == tag:
                del self.stack[i:]
                return
            if TAG_RANK.get(name, 100) > rank:
                return

    def handle_data(self, data):
        top = self.stack[-1]
        if top.name in SKIP_TEXT:
            return
        if top.children and isinstance(top.children[-1], str):
            top.children[-1] += data
        else:
            top.children.append(data)


def parse_html(text):
    """Страница -> корневой Node."""
    b = _TreeBuilder()
    b.feed(text)
    b.close()
    return b.root
