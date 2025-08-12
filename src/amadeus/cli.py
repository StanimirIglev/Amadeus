# src/amadeus/cli.py
from __future__ import annotations

import argparse
import math
import re
import runpy
from pathlib import Path
from typing import TYPE_CHECKING, Any

from amadeus.factory import TestBotFactory

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from amadeus.framework import TestDirector

_MAX_MINUTES = 1440  # 24 hours
_MAX_ITERATIONS = 100000

_DURATION_RE = re.compile(r"^\s*(\d+)\s*([smhSMH])\s*$")


def _parse_duration_to_minutes(s: str) -> int:
    """Parse a duration string into minutes.

    Parse '10s', '5m', or '2h' into integer minutes.
    Seconds are rounded up to the next whole minute.
    """
    m = _DURATION_RE.match(s or "")
    if not m:
        raise argparse.ArgumentTypeError(
            "Duration must look like '90s', '5m', or '2h'.",
        )
    value = int(m.group(1))
    unit = m.group(2).lower()
    if unit == "s":
        return max(1, math.ceil(value / 60))  # round up; never 0
    if unit == "m":
        return value
    if unit == "h":
        return value * 60
    raise argparse.ArgumentTypeError("Unsupported duration unit.")


def _load_config_namespace(config_path: str | Path) -> dict[str, Any]:
    """Load a Python config file and return its global namespace.

    Execute the given .py file and return its global namespace (as a dict).
    Users will define parameter OBJECTS here (dict grammars, ISLa strings,
    runner instances, processors as callables, etc.).
    """
    path = Path(config_path).expanduser().resolve()
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    ns = runpy.run_path(str(path))
    return {
        k: v
        for k, v in ns.items()
        if not k.startswith("__") and k not in {"__builtins__"}
    }


def _pick_kwargs(
    factory_fn: Callable[..., Any], ns: Mapping[str, Any]
) -> dict[str, Any]:
    """Pick only relevant kwargs for the factory function.

    Keep only names from the config that match parameters of the selected factory function.
    This lets the CLI stay agnostic to the exact signature of factory methods.
    """
    import inspect

    sig = inspect.signature(factory_fn)
    accepted = {
        p.name
        for p in sig.parameters.values()
        if p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)
    }
    return {k: v for k, v in ns.items() if k in accepted}


def _build_test_bot(
    mode: str,
    semantic: bool,
    config_ns: Mapping[str, Any],
) -> TestDirector:
    """Build a TestDirector instance based on the selected mode and config."""
    if mode == "differential":
        fn_name = (
            "create_semantic_differential_test_bot"
            if semantic
            else "create_default_differential_test_bot"
        )
    elif mode == "metamorphic":
        fn_name = "create_default_metamorphic_test_bot"
    else:
        raise ValueError(f"Unknown mode: {mode}")

    try:
        factory_fn = getattr(TestBotFactory, fn_name)
    except AttributeError as e:
        raise RuntimeError(
            f"Factory method '{fn_name}' not found.",
        ) from e

    kwargs = _pick_kwargs(factory_fn, config_ns)
    return factory_fn(**kwargs)  # type: ignore


def _run_campaign(
    test_bot: TestDirector,
    iterations: int | None,
    minutes: int | None,
) -> None:
    """Run the test bot campaign with specified limits."""
    if iterations is None and minutes is None:
        raise ValueError("Provide exactly one of --iterations or --duration.")
    if iterations is not None and minutes is not None:
        raise ValueError("Provide exactly one of --iterations or --duration, not both.")

    if iterations is not None:
        test_bot.run(iterations=iterations, minutes=_MAX_MINUTES)
    else:
        test_bot.run(iterations=_MAX_ITERATIONS, minutes=minutes)


def _add_common_run_args(p: argparse.ArgumentParser) -> None:
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument(
        "--iterations",
        type=int,
        help="Number of iterations to run.",
    )
    g.add_argument(
        "--duration",
        type=_parse_duration_to_minutes,
        metavar="DUR",
        help="How long to run (e.g., '90s', '5m', '2h').",
    )
    p.add_argument(
        "--config",
        required=True,
        help="Path to a Python config file providing parameter OBJECTS (no callables needed).",
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="amadeus",
        description="Amadeus: run differential or metamorphic testing campaigns.",
    )
    sub = parser.add_subparsers(dest="subcmd", required=True)

    # differential
    p_diff = sub.add_parser("differential", help="Run differential testing.")
    _add_common_run_args(p_diff)
    p_diff.add_argument(
        "--semantic",
        action="store_true",
        help="Use semantic differential testing.",
    )

    # metamorphic
    p_meta = sub.add_parser("metamorphic", help="Run metamorphic testing.")
    _add_common_run_args(p_meta)

    args = parser.parse_args(argv)

    config_ns = _load_config_namespace(args.config)
    test_bot = _build_test_bot(
        mode=args.subcmd,
        semantic=getattr(args, "semantic", False),
        config_ns=config_ns,
    )
    iterations = getattr(args, "iterations", None)
    minutes = getattr(args, "duration", None)
    _run_campaign(test_bot, iterations=iterations, minutes=minutes)


if __name__ == "__main__":
    main()
