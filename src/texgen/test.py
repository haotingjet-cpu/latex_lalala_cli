import time
from argparse import Namespace
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import Any, Self

from .result import Result


def all_test(args: Namespace):
    test = Test()
    from .new.test_new import test_new

    test += test_new()
    test.run_test()


@dataclass
class Test:
    test_list: list[tuple[Callable[..., Result[None, str]], str, Sequence[Any]]] = (
        field(default_factory=list)
    )

    def add(
        self, func: Callable[..., Result[None, str]], desc: str = "", *args: Any
    ) -> Self:
        actual_desc = desc or f"[{func.__name__}]"
        self.test_list.append((func, actual_desc, args))
        return self

    def __add__(self, other: Self) -> Self:
        return self.__class__(self.test_list + other.test_list)

    def __iadd__(self, other: Self) -> Self:
        self.test_list.extend(other.test_list)
        return self

    def __len__(self) -> int:
        return len(self.test_list)

    def run_test(self):
        start_time = time.perf_counter()
        results = self._test()
        total_time = (time.perf_counter() - start_time) * 1000
        self._display(results, total_time)

    @staticmethod
    def _display(results: list[tuple[bool, str, str, float]], total_time: float):
        # 定義 ANSI 顏色與樣式
        GREEN = "\033[32m"
        RED = "\033[31m"
        YELLOW = "\033[33m"
        GRAY = "\033[90m"
        BOLD = "\033[1m"
        RESET = "\033[0m"

        total = len(results)
        passed = sum(1 for r in results if r[0])
        failed = total - passed

        print(f"\n{BOLD}Running {total} tests...{RESET}")
        print(f"{GRAY}{'─' * 50}{RESET}")

        for is_ok, desc, err_msg, elapsed in results:
            status = f"{GREEN}✔ PASS{RESET}" if is_ok else f"{RED}✘ FAIL{RESET}"
            time_str = f"{GRAY}({elapsed:.2f}ms){RESET}"
            print(f"{status} │ {desc} {time_str}")

            if not is_ok and err_msg:
                formatted_err = err_msg.replace("\n", "\n        ")
                print(f"       {RED}└─▶{RESET} {YELLOW}{formatted_err}{RESET}")

        print(f"{GRAY}{'─' * 50}{RESET}")

        summary_color = GREEN if failed == 0 else RED
        print(
            f"{BOLD}Summary:{RESET} "
            f"{GREEN}{passed} passed{RESET}, "
            f"{RED}{failed} failed{RESET}, "
            f"{total} total "
            f"{GRAY}(in {total_time:.2f}ms){RESET}"
        )
        if failed == 0 and total > 0:
            print(f"{summary_color}{BOLD}All tests passed successfully!{RESET}\n")
        else:
            print()

    def _test(self) -> list[tuple[bool, str, str, float]]:
        results: list[tuple[bool, str, str, float]] = []
        for func, desc, args in self.test_list:
            t0 = time.perf_counter()
            try:
                res = func(*args)
                elapsed = (time.perf_counter() - t0) * 1000

                def on_ok(
                    _, desc: str = desc, elapsed: float = elapsed
                ) -> tuple[bool, str, str, float]:
                    return (True, desc, "", elapsed)

                def on_err(
                    s: str, desc: str = desc, elapsed: float = elapsed
                ) -> tuple[bool, str, str, float]:
                    return (False, desc, str(s), elapsed)

                r: tuple[bool, str, str, float] = res.match(
                    ok=on_ok,
                    err=on_err,
                )
            except Exception as e:  # noqa: BLE001
                elapsed = (time.perf_counter() - t0) * 1000
                r = (False, desc, f"Uncaught {type(e).__name__}: {e}", elapsed)

            results.append(r)
        return results
