from dataclasses import dataclass, field
from typing import Protocol

# from isla.repair_solver import RepairSolver
# from fandango import Fandango
from isla.solver import ISLaSolver
from syntax_symphony.fuzzer import SyntaxSymphony
from syntax_symphony.grammar import (
    Grammar as SyntaxSymphonyGrammar,
)

from amadeus.typedefs import Grammar, ISLaFml, ISLaSolverConfig
from amadeus.utils.isla_helpers import create_solver


class GeneratorBackend(Protocol):
    """Anything that can produce a "valid" input string."""

    def generate(self) -> str:
        """Generate a "valid" string."""
        ...


@dataclass(frozen=True)
class GrammarFuzzerConfig:
    """Configuration for grmammar-based fuzzers."""

    kcov: int = 2
    min_depth: int = 1
    max_depth: int = 9

    def __post_init__(self) -> None:
        """Validate the configuration parameters."""
        if self.min_depth < 0 or self.max_depth < 0:
            raise ValueError("Depth values must be non-negative")
        if self.min_depth > self.max_depth:
            raise ValueError("min_depth must be <= max_depth")


@dataclass(frozen=True)
class GeneratorConfig:
    """Configuration for the generator backend."""

    fuzzer_config: GrammarFuzzerConfig = field(default_factory=GrammarFuzzerConfig)
    solver_config: ISLaSolverConfig = field(default_factory=ISLaSolverConfig)


class GrammarBasedGenerator(GeneratorBackend):
    """A generator that uses a grammar to produce valid strings."""

    def __init__(self, grammar: Grammar, config: GrammarFuzzerConfig) -> None:
        """Initialize the generator backend with a grammar.

        Args:
            grammar (Grammar): The grammar to use for generation.
            config (GeneratorFuzzerConfig): The configuration for the generator.
        """
        self._fuzzer = SyntaxSymphony(
            SyntaxSymphonyGrammar(grammar),
            kcov=config.kcov,
            min_depth=config.min_depth,
            max_depth=config.max_depth,
        )

    @property
    def fuzzer(self) -> SyntaxSymphony:
        """Get the fuzzer used for generation.

        Returns:
            SyntaxSymphony: The fuzzer instance.
        """
        return self._fuzzer

    def generate(self) -> str:
        """Generate a "valid" string using the grammar.

        Returns:
            str: A generated string.
        """
        try:
            return str(self._fuzzer.fuzz())
        except Exception as e:
            raise RuntimeError("Grammar fuzzer failed") from e


class ISLaSolverGenerator(GeneratorBackend):
    """A generator that uses an ISLa solver to produce valid strings."""

    def __init__(
        self,
        grammar: Grammar,
        formula: ISLaFml,
        config: ISLaSolverConfig,
    ) -> None:
        """Initialize the ISLa solver backend with a grammar and formula.

        Args:
            grammar (Grammar): The grammar to use for generation.
            formula (ISLaFml): The formula to use for generation.
            config (ISLaSolverConfig): The configuration for the generator.
        """
        self._solver = create_solver(
            grammar=grammar,
            formula=formula,
            configuration=config,
        )

    @property
    def solver(self) -> ISLaSolver:
        """Get the ISLa solver used for generation.

        Returns:
            ISLaSolver: The ISLa solver instance.
        """
        return self._solver

    def generate(self) -> str:
        """Generate a "valid" string using the ISLa solver.

        Returns:
            str: A generated string.
        """
        try:
            return str(self._solver.solve())
        except StopIteration as e:
            raise StopIteration(
                "ISLaSolver couldn't find a solution",
            ) from e
        except Exception as e:
            raise RuntimeError(f"ISLaSolver failed: {e}") from e


# class FandangoGenerator(GeneratorBackend):
#     """A generator that uses Fandango to produce valid strings."""

#     def __init__(self, fan_grammar: str, constraints: list[str]) -> None:
#         """Initialize the Fandango generator with the specified files.

#         Args:
#             fan_grammar (str): The grammar for the Fandango generator.
#             constraints (list[str]): The constraints for the Fandango generator.
#         """
#         self._fandango = Fandango(fan_files=fan_grammar, constraints=constraints)
#         self._inputs = self._fandango.fuzz()

#     @property
#     def fandango(self) -> Fandango:
#         """Get the Fandango instance used for generation.

#         Returns:
#             Fandango: The Fandango instance.
#         """
#         return self._fandango

#     def generate(self) -> str:
#         """Generate a "valid" string using Fandango.

#         Returns:
#             str: A generated string.
#         """
#         if not self._inputs:
#             self._inputs = self._fandango.fuzz()
#         return str(self._inputs.pop())


# Factory Functions


def make_grammar_generator(
    grammar: Grammar,
    config: GeneratorConfig = GeneratorConfig(),
) -> GeneratorBackend:
    """Create a grammar-based generator backend.

    Args:
        grammar (Grammar): The grammar to use for generation.
        config (GeneratorConfig): The configuration for the generator.

    Returns:
        GeneratorBackend: A generator backend instance.
    """
    return GrammarBasedGenerator(grammar, config=config.fuzzer_config)


def make_solver_generator(
    grammar: Grammar,
    formula: ISLaFml = "true",
    config: GeneratorConfig = GeneratorConfig(),
) -> GeneratorBackend:
    """Create an ISLa solver backend.

    Args:
        grammar (Grammar): The grammar to use for generation.
        formula (ISLaFml, optional): The formula to use for generation.
            Defaults to "true".
        config (GeneratorConfig): The configuration for the generator.

    Returns:
        ISLaSolverBackend: An ISLa solver backend instance.
    """
    return ISLaSolverGenerator(grammar, formula=formula, config=config.solver_config)


# def make_fandango_generator(
#     fan_grammar: str,
#     constraints: list[str],
# ) -> GeneratorBackend:
#     """Create a Fandango generator backend.

#     Args:
#         fan_grammar (str): The grammar for the Fandango generator.
#         constraints (list[str]): The constraints for the Fandango generator.

#     Returns:
#         GeneratorBackend: A Fandango generator backend instance.
#     """
#     return FandangoGenerator(fan_grammar, constraints)
