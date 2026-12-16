from .tex import Word, istr

start_word = istr(r"\begin{document}")
end_word = istr(r"\end{document}")
interval = istr("")
artical_set = istr(r"\documentclass[12pt]{article}")

date = Word.date
author = Word.author
title = Word.title

# 所有 help word
graphicx_help_word = istr("""[graphicx usage]
\\includegraphics[width=3cm, align=c]{image/picture.jpg}
""")

minted_help_word = istr("""[minted usage]
\\begin{minted}[frame=lines, linenos, fontsize=\\small]{rust}
fn main()
{
    println!("using minted!");
}
\\end{minted}
""")

bib_help_word = istr("""[BibLaTeX usage]
引用使用 \\parencite{key} 或 \\textcite{key}
""")

auto_include = (
    Word.use_package(
        [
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
            "array",
        ]
    )
    + Word.use_package(["hyperref"], behind=True)
    + Word(help_word=graphicx_help_word)
)

lua_cjk = Word.use_package(["luatexja-fontspec"])
xeCJK = Word.use_package(["xeCJK"])

compiler_list: list[tuple[str, int, Word]] = [
    ("pdflatex", 1, Word()),
    ("lualatex", 4, lua_cjk),
    ("xelatex", 5, xeCJK),
]


def get_chinese_package_from_mode(mode: int) -> Word:
    for _, cmode, word in compiler_list:
        if mode == cmode:
            return word
    return Word()


minted = Word.use_package(["minted"]) + Word(help_word=minted_help_word)

bib = Word.use_package([("biblatex", "backend=biber, style=apa")]) + Word(
    outer_front=istr(r"\addbibresource{references.bib}"),
    inner_back_word=istr(r"\printbibliography[title={references}]"),
    help_word=bib_help_word,
)


def latexmkrc(minted: bool, compiler: str, mode: int):
    s = "-shell-escape" if minted else ""
    return rf"""#
$pdf_mode = {mode};

${compiler} = '{compiler} {s} -file-line-error -halt-on-error -interaction=nonstopmode -synctex=1 %O %S';

$bibtex_use = 2;

$out_dir = 'build';

$clean_ext = 'synctex.gz synctex.gz(busy) run.xml tex.bak bbl bcf fdb_latexmk fls nav snm vrb';
"""
