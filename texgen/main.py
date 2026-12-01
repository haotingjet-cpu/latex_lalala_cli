import argparse
from .result import Result
from .new import new_runtime

@Result.catch
def main() -> Result[None, str]:
    """help:
    -q : 靜默執行
    -ni: 不生成 image 資料夾
    -nm: 不生成預設 title page
    -b, --bib:  建立 bib 檔案
    -n, --name: 指定資料夾名稱
    -h, --help: 取得指令說明
    -d, --date: 指定日期, 預設 `\\today`
    -t, --title :   指定專案標題
    -a, --author:   指定作者名稱
    -m, --minted:   使用 minted 套件
    -c, --compiler: 指定編譯器(尚未實作)"""
    parser = argparse.ArgumentParser(description="latex 專案管理器")
    subparsers = parser.add_subparsers(dest="command", required=True, help="可用的子命令")
    parser_new = subparsers.add_parser("new", help="建立初始化環境")
    parser_new.add_argument("-q", action="store_false", help="靜默執行", dest="to_display")
    parser_new.add_argument("-ni", action="store_false", help="不生成 image 資料夾", dest="image")
    parser_new.add_argument("-nm", action="store_false", help="不生成 title page", dest="make_title")
    parser_new.add_argument("-b", "--bib", action="store_true", help="是否引入 biblatex")
    parser_new.add_argument("-n", "--name", type=str, default=None, help="資料夾名稱")
    parser_new.add_argument("-d", "--date", type=str, default=None, help="作品日期")
    parser_new.add_argument("-t", "--title", type=str, default=None, help="作品標題")
    parser_new.add_argument("-a", "--author", type=str, default=None, help="作者名稱")
    parser_new.add_argument("-m", "--minted" , action="store_true", help="使用 minted 套件")
    parser_new.add_argument("-c", "--compiler", type=str, default="lualatex", help="使用的編譯器")

    parser_new.set_defaults(func=new_runtime)
    
    args = parser.parse_args()

    args.func(args)
    
    return Result.Ok()
def cli() -> None:
    main().match(
        ok=lambda _: None,
        err=lambda msg: print(f"專案建立失敗：{msg}"),
    )
    
if __name__ == "__main__":
    cli()
