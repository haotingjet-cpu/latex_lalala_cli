import argparse
from .result import Result
from .new import create_grg_option
from .test import all_test
from .build_cmd import create_build_opt, create_clean_opt

@Result.safe(err_msg=True)
def main():
    parser = argparse.ArgumentParser(description="latex 專案管理器")
    subparsers = parser.add_subparsers(dest="command", required=True, help="可用的子命令")
    parser_new = subparsers.add_parser("new", help="建立初始化環境")
    create_grg_option(parser_new)
    
    parser_test = subparsers.add_parser("test", help="測試")
    
    parser_build = subparsers.add_parser("build", help="編譯")
    create_build_opt(parser_build)
    
    parser_clean = subparsers.add_parser("clean", help="清理暫存檔")
    create_clean_opt(parser_clean)
    
    parser_test.set_defaults(func=all_test)
    args = parser.parse_args()

    args.func(args)
    

def cli() -> None:
    main().match(
        ok=lambda _: None,
        err=lambda msg: print(f"專案建立失敗：{msg}"),
    )
    
if __name__ == "__main__":
    cli()
