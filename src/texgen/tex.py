from collections.abc import Callable
from dataclasses import dataclass, field


class istr:
    def __init__(self, word=None) -> None:
        self.word: str | None = word

    @classmethod
    def use_package(cls, package: str, setting: str | None = None) -> "istr":
        setting = "[" + setting + "]" if setting else ""
        return cls(rf"\usepackage{setting}{{{package}}}")

    @classmethod
    def author(cls, name: str) -> "istr":
        return cls(rf"\author{{{name}}}")

    @classmethod
    def date(cls, date: str) -> "istr":
        return cls(rf"\date{{{date}}}")

    @classmethod
    def title(cls, text: str) -> "istr":
        return cls(rf"\title{{{text}}}")

    def __add__(self, other: "istr") -> "istr":
        if self.word is not None:
            if other.word is not None:
                return self.__class__(
                    (self.word or "") + "\n" + (other.word or "")
                )  # 反正 None 一定不是
            else:
                return self
        else:
            return other  # 不管 other 是不是 None 反正一定是跟 other 一樣

    def unpack(self) -> str:
        return self.word or ""

    def each_line(self, func: Callable[[str], str]) -> "istr":
        word = self.word
        if word is None:
            return self.__class__(None)
        new_word = "\n".join(func(line) for line in word.splitlines())
        return self.__class__(new_word)

    def add_annotation(self) -> "istr":
        return self.each_line(lambda s: "% " + s)


_IncludeTypes = str | tuple[str, str]


@dataclass
class IncludesType:
    include: list[_IncludeTypes] = field(default_factory=list)
    behind_include: list[_IncludeTypes] = field(default_factory=list)

    def __add__(self, other: "IncludesType") -> "IncludesType":
        return self.__class__(
            include=self.include + other.include,
            behind_include=self.behind_include + other.behind_include,
        )

    @staticmethod
    def _keep_last_by_key(items: list[_IncludeTypes]):
        dedup_map: dict[str, _IncludeTypes] = {}
        for item in reversed(items):
            key = item[0] if isinstance(item, tuple) else item
            if key not in dedup_map:
                dedup_map[key] = item
        return list(dedup_map.values())[::-1]

    def unpack(self) -> istr:
        package = self._keep_last_by_key(self.include + self.behind_include)

        include = istr()
        for opt in package:
            if isinstance(opt, str):
                include += istr.use_package(opt)
            else:
                include += istr.use_package(opt[0], opt[1])

        return include


@dataclass
class Word:
    include_word: IncludesType = field(default_factory=IncludesType)
    outer_front: istr = field(default_factory=istr)
    inner_front_word: istr = field(default_factory=istr)
    inner_back_word: istr = field(default_factory=istr)
    help_word: istr = field(default_factory=istr)
    maketitle: bool = False

    @classmethod
    def use_package(cls, packages: list[_IncludeTypes], behind=False) -> "Word":
        if behind:
            return cls(include_word=IncludesType(behind_include=list(packages)))
        else:
            return cls(include_word=IncludesType(include=list(packages)))

    @classmethod
    def date(cls, date: str, maketitle=True) -> "Word":
        return cls(outer_front=istr.date(date), maketitle=maketitle)

    @classmethod
    def author(cls, name: str, maketitle=True) -> "Word":
        return cls(outer_front=istr.author(name), maketitle=maketitle)

    @classmethod
    def title(cls, text: str, maketitle=True) -> "Word":
        return cls(outer_front=istr.title(text), maketitle=maketitle)

    def __add__(self, other: "Word") -> "Word":
        new = self.__class__(
            maketitle=self.maketitle or other.maketitle,
            include_word=self.include_word + other.include_word,
            outer_front=self.outer_front + other.outer_front,
            inner_front_word=self.inner_front_word + other.inner_front_word,
            inner_back_word=self.inner_back_word + other.inner_back_word,
            help_word=self.help_word + other.help_word,
        )
        return new

    def __iadd__(self, other: "Word"):
        self.maketitle = self.maketitle or other.maketitle
        self.include_word += other.include_word
        self.outer_front += other.outer_front
        self.inner_front_word += other.inner_front_word
        self.inner_back_word += other.inner_back_word
        self.help_word += other.help_word

        return self
