from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from subprocess import CompletedProcess
from typing import TYPE_CHECKING, Any, Protocol, TypeAlias, TypeVar, runtime_checkable

from isla import language

# from isla.fuzzer import GrammarCoverageFuzzer, GrammarFuzzer
from isla.isla_predicates import (
    COUNT_PREDICATE,
    STANDARD_SEMANTIC_PREDICATES,
    STANDARD_STRUCTURAL_PREDICATES,
)

from amadeus.isla_predicates import (
    PERMUTE_PREDICATE,
    SORT_PREDICATE,
    SORTED_PREDICATE,
)
from amadeus.utils.symphony_wrapper import SSWrapper

if TYPE_CHECKING:
    from .runners.runner import Runner

Grammar: TypeAlias = dict[str, list[str]]
ISLaFml: TypeAlias = str

T = TypeVar("T")
ImmutableList: TypeAlias = tuple[T, ...]


class Outcome(Enum):
    """Defines the acceptable outcomes of a test case."""

    PASS = "PASS"  # noqa: S105
    FAIL = "FAIL"
    TIMEOUT = "TIMEOUT"
    UNKNOWN = "UNKNOWN"
    UNRESOLVED = "UNRESOLVED"


@dataclass
class ExecutionResult:
    """Result of executing a test case.

    Attributes:
        outcome (Outcome): The outcome of the test case.
        input (str): The input provided to the system under test.
        output (Union[str, None]): The output produced by the system under test.
        process_outcome (Union[Exception, subprocess.CompletedProcess[Any]]):
            The resulting exception or subprocess.CompletedProcess object.
    """

    outcome: Outcome
    input: str
    original_output: str | None
    process_outcome: Exception | CompletedProcess[Any] | None = None
    processed_output: str | None = None

    @property
    def output(self) -> str | None:
        """Return the evaluated output."""
        return self.processed_output or self.original_output

    def __repr__(self) -> str:
        """Return a string representation of the execution result."""
        p = (
            f"outcome={self.outcome.value}, "
            f'input="{self.input}", '
            f'output="{self.output}", '
        )
        return f"ExecutionResult({p})"


@dataclass(frozen=True)
class Execution:
    """An execution of a test input by a runner.

    Attributes:
        runner (Runner): The runner used for the execution.
        result (ExecutionResult): The result of the execution.
    """

    runner: "Runner[Any]"
    result: ExecutionResult

    def __repr__(self) -> str:
        """Return a string representation of the execution."""
        return f"Execution(runner={self.runner}, result={self.result})"


TestResults: TypeAlias = dict[str, list[Execution]]


class EvaluationOutcome(Enum):
    """Evaluation outcomes."""

    PASS = "PASS"  # noqa: S105
    FAIL = "FAIL"
    TIMEOUT = "TIMEOUT"
    UNKNOWN = "UNKNOWN"


class ReturnCode(Enum):
    """Return codes for the evaluation."""

    SUCCESS = 0
    OUTCOME_ERROR = 1  # Different outcomes
    VALIDITY_ERROR = 2  # Syntax or semantic error
    DIFFERENTIAL_ERROR = 3  # Syntactical or semantic difference
    IO_ERROR = 4  # Input-output error
    METAMORPHIC_ERROR = 5  # Metamorphic error


@dataclass
class EvaluationResult:
    """Result of an evaluation.

    Attributes:
        outcome: The outcome of the evaluation.
        msg: A message describing the evaluation result.
        runs: A dictionary mapping runs to executions.
    """

    outcome: EvaluationOutcome
    return_code: ReturnCode
    runs: list[Execution]

    def __repr__(self) -> str:
        """Return a string representation of the evaluation result."""
        p = (
            f"outcome={self.outcome.value}, "
            f"return_code={self.return_code.name}, "
            f"runs={len(self.runs)}"
        )
        return f"EvaluationResult({p})"


SEMANTIC_PREDICATES = STANDARD_SEMANTIC_PREDICATES.union(
    {SORT_PREDICATE, SORTED_PREDICATE, PERMUTE_PREDICATE},
)


@dataclass(frozen=True)
class ISLaSolverConfig:
    """Configuration options for the ISLaSolver."""

    structural_predicates: frozenset[language.StructuralPredicate] = (
        STANDARD_STRUCTURAL_PREDICATES
    )

    semantic_predicates: frozenset[language.SemanticPredicate] = SEMANTIC_PREDICATES
    max_number_free_instantiations: int = 10
    max_number_smt_instantiations: int = 10
    max_number_tree_insertion_results: int = 10
    enforce_unique_trees_in_queue: bool = False
    timeout_seconds: int | None = None
    global_fuzzer: bool = False
    predicates_unique_in_int_arg: tuple[language.SemanticPredicate, ...] = (
        COUNT_PREDICATE,
    )
    fuzzer_factory: Callable[[Grammar], Any] = lambda grammar: SSWrapper(
        grammar,
        kcov=1,
        min_depth=1,
        max_depth=10,
    )
    # fuzzer_factory: Callable[[Grammar], GrammarFuzzer] = (
    #     lambda grammar: GrammarCoverageFuzzer(grammar)
    # )
    tree_insertion_methods: int | None = None
    activate_unsat_support: bool = True  # TODO: Should we disable this?
    grammar_unwinding_threshold: int = 4  # TODO: Experiment with various values
    enable_optimized_z3_queries: bool = False


DEAULT_ISLA_SOLVER_CONFIG = ISLaSolverConfig()


@runtime_checkable
class Parser(Protocol):
    """Protocol for a parser that can parse generated inputs."""

    def parse(self, inp: str) -> Any:  # TODO: How to type this better?
        """Parse the input string and return the parsed result.

        Args:
            inp (str): The input string to parse.

        Returns:
            Any: The parsed result, typically a parse tree.
        """
        ...
