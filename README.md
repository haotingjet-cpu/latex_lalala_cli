[English](./README-en.md) | **繁體中文**

<div align="center">
    <div>
    <h1>latex_lalala_cli</h1>
    <h3>小型 latex 專案管理器，純 python 標準庫依賴，安裝簡便使用直覺</h3>
    <p>告別麻煩的古老管理器，簡化複雜的 latex 建置語法</p>
    </div>
    <div>
        <img alt="GitHub License" src="https://img.shields.io/github/license/haotingjet-cpu/latex_lalala_cli">
        <img src="https://img.shields.io/badge/python-3670A0?style=flat-square&logo=python&logoColor=ffdd54" alt="Python">
        <img src="https://img.shields.io/badge/-LaTeX-008080?style=flat&logo=latex&logoColor=white", alt="LaTex">
        <img src="https://img.shields.io/badge/latexmk-008080?style=flat-square&logoColor=white">
    </div>
</div>

## 環境要求
- python >= 3.12
- latex compiler
所有系統皆可以使用，但windows、mac用戶要注意是否有裝 latexmk。

### windows
[官方網頁](https://strawberryperl.com/) 
* 使用`MikTex`: 進入 `MiKTeX Console`後搜尋`latexmk`安裝
* 使用`TeX Live`: cmd` 執行 `tlmgr install latexmk`
### Mac
* 使用 `MacTeX`: 預設有裝
* 使用 `BasicTeX`: `sudo tlmgr update --self && sudo tlmgr install latexmk`

如果可能會使用 `minted` 渲染程式碼，需要
- pygmentize

## 安裝方式
如果有安裝 git:
```sh
git clone https://github.com/haotingjet-cpu/latex_lalala_cli.git
```
如果沒有安裝 git 請前往[專案連結](https://github.com/haotingjet-cpu/latex_lalala_cli)下載壓縮檔
取得原始碼後
```sh
cd latex_lalala_cli
pip install -e .
```
即可安裝

### 取消安裝
```sh
pip uninstall texgen
```

## 使用方法

### 建立新專案
以預設值建立專案
```
texgen new
```
#### 參數選項
|選項|簡寫|參數|預設值|說明|
|:---|:---|:---|:---|:---|
| - |`-q`|-| `False`|靜默執行|
| - |`-ni`|-|`False`|不生成 image 資料夾|
|`--bib`|`-b`|-|`False`|建立 `references.bib`|
|`--name`|`-n`| `<NAME>`|`project`|專案資料夾名稱|
|`--help`|`-h`|-|-|取得指令說明|
|`--date`|`-d`| `<DATE>`|`\today`|指定專案日期|
|`--author`|`-a`| `<NAME>`|`None`|指定作者名稱|
|`--minted`|`-m`| - | `False`| 添加使用 `minted`|
|`--compiler`|`-c`| `<COMPILER>`| `lualatex`| 指定編譯器|

支援的編譯器: [`lualatex`, `xelatex`, `pdflatex`]

### 編譯專案
```
texgen build
```
參數：
`--watch`, `--pvc` 可持續追蹤檔案是否有變更，有變更自動編譯

### 清理快取檔
```
texgen clean
```
將 `build/` 下清除除了 `main.pdf` 以外的編譯快取檔案

### 範例
```sh
texgen new -n "my_latex_project" -a "athena" --bib --minted
```
## 生成的專案架構
```text
project/
├── build/          # latexmk 編譯後暫存檔 (編譯後才出現)
├── image/          # 照片存放區 (參數添加 -ni 就不會建立)
├── main.tex        # 主文件
├── references.bib  # 文獻參考檔 (需使用參數 -b, --bib)
└── .latexmkrc      # 編譯設定
```