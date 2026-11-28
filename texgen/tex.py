from dataclasses import dataclass, field
from typing import Self, TypeAlias

class istr():
    def __init__(self, word=None) -> None:
        self.word: str|None = word
    
    @classmethod
    def use_package(cls, package: str, setting:str | None = None ) -> Self:
        setting = "[" + setting+ "]" if setting else ""
        return cls(fr"\usepackage{setting}{{{package}}}")
    
    @classmethod
    def author(cls, name: str) -> Self:
        return cls(fr"\author{{{name}}}")
    
    @classmethod
    def date(cls, date: str | None) -> Self:
        if date is None:
            date = r"\today"
        return cls(fr"\date{{{date}}}")
    
    @classmethod
    def title(cls, text: str) -> Self:
        return cls(rf"\title{{{text}}}")
        
    def __add__(self, other: Self) -> Self:
        if self.word is not None:
            if other.word is not None:
                return self.__class__((self.word or "") + "\n" + (other.word or "")) # 反正 None 一定不是
            else:
                return self
        else:
            return other # 不管 other 是不是 None 反正一定是跟 other 一樣
    
    def unpack(self) -> str:
        return (self.word or "")

_start_word = istr(r"\begin{document}")
_end_word = istr(r"\end{document}")
_interval = istr("")
artical_set = istr(r"\documentclass[12pt]{article}")

_include_type: TypeAlias = str | tuple[str, str]
@dataclass
class IncludesType():
    include: list[_include_type] = field(default_factory=list)
    behind_include: list[_include_type] = field(default_factory=list)
    
    def __add__(self, other: Self) -> Self:
        return self.__class__(
            include=self.include + other.include,
            behind_include = self.behind_include + other.behind_include
            )
    
    @staticmethod
    def _keep_last_by_key(items: list[_include_type]):
        dedup_map: dict[str, _include_type] = {}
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
class Word():
    include_word: IncludesType = field(default_factory=IncludesType)
    outer_front: istr = istr()
    inner_front_word:istr = istr()
    inner_back_word: istr = istr()
    help_word: istr = istr()
    maketitle: bool = False
    
    @classmethod
    def use_package(cls, packages: list[_include_type ], behind=False) -> Self:
        include = IncludesType()
        if behind:
            return cls(include_word=IncludesType(behind_include=list(packages)))
        else:
            return cls(include_word=IncludesType(include=list(packages)))

    @classmethod
    def date(cls, date: str | None = None) -> Self:
        return  cls(outer_front = istr.date(date), maketitle = True)
    
    @classmethod
    def author(cls, name: str) -> Self:
        return cls(outer_front=istr.author(name), maketitle = True)
    
    @classmethod
    def title(cls, text: str) -> Self:
        return cls(outer_front=istr.title(text), maketitle=True)

    
    def __add__(self, other: Self) -> Self:
        new =  self.__class__(
        maketitle = self.maketitle or other.maketitle,
        include_word = self.include_word + other.include_word,
        outer_front = self.outer_front + other.outer_front,
        inner_front_word = self.inner_front_word + other.inner_front_word,
        inner_back_word = self.inner_back_word + other.inner_back_word,
        help_word = self.help_word + other.help_word,
        )
        return new
    
    def __iadd__(self, other: Self) -> Self:
        self.maketitle = self.maketitle or other.maketitle
        self.include_word +=  other.include_word
        self.outer_front += other.outer_front
        self.inner_front_word += other.inner_front_word
        self.inner_back_word +=  other.inner_back_word
        self.help_word +=  other.help_word
        
        return self
    
    def unpack(self) -> str:
        s = (artical_set 
             + self.include_word.unpack()
             + _interval
             + self.outer_front
             + _interval
             + _start_word 
             + self.inner_front_word
             + (istr(r"\maketitle") if self.maketitle else istr())
             + _interval
             + self.inner_back_word 
             + _end_word 
             + _interval
             + self.help_word
             )
        return s.unpack()

date = Word.date
author = Word.author
title = Word.title

auto_include = Word.use_package([
    ("geometry", "a4paper,margin=2cm"),
    "setspace",
    "indentfirst",
    "graphicx",
    "amsmath",
    "amssymb",
    "booktabs",
    "threeparttable",
    "subcaption",
    "float",
    "enumitem",
    "zhnumber",
    "graphbox",
    "array"
    ]) + Word.use_package(["hyperref"], behind=True)

lua_cjk = (Word.use_package(["luatexja-fontspec"]))
minted = (Word.use_package(["minted"]))
bib = ( Word.use_package([("biblatex", "backend=biber, style=apa")]) 
        + Word(
            outer_front=istr(r"\addbibresource{references.bib}"),
            inner_back_word=istr(r"\printbibliography[title={references}]"),
            help_word=istr("% [BibLaTeX 提示] 引用請用 \\parencite{key} 或 \\textcite{key}"),
            ))

def latexmkrc(minted: bool):
    s = f"-shell-escape" if minted else ""
    return fr"""#
$pdf_mode = 4;

$lualatex = 'lualatex {s} -file-line-error -halt-on-error -interaction=nonstopmode -synctex=1 %O %S';

$bibtex_use = 2;

$out_dir = 'build';

$clean_ext = 'synctex.gz synctex.gz(busy) run.xml tex.bak bbl bcf fdb_latexmk fls nav snm vrb';
"""