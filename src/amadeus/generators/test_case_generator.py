from abc import ABC, abstractmethod

from isla.solver import ISLaSolver

from amadeus.generators.generator_backend import (
    GeneratorBackend,
    GeneratorConfig,
    make_grammar_generator,
)
from amadeus.typedefs import Grammar, ImmutableList
from amadeus.utils import logger
from amadeus.utils.isla_helpers import create_solver


class TestCaseGenerator(ABC):
    """An abstract class for test case generators.

    Test case generators are responsible for generating test cases
    for the system under test.

    Methods:
        generate_input: Generates a single input.
        generate_test_case: Generates a tuple of inputs representing a test case.
    """

    def __init__(self, backend: GeneratorBackend) -> None:
        """Initialize a TestCaseGenerator instance.

        Args:
            backend (GeneratorBackend): The generator backend.
        """
        self._backend = backend
        self.log = logger.get_logger(type(self).__name__)

    def generate_input(self) -> str:
        """Generate a single input.

        The produced input satisfies the syntactic rules of the grammar,
        as well as the semantic constraints, if provided.

        Returns:
            str: A valid input for the system under test.
        """
        self.log.debug(
            "Using backend %s to generate input.",
            type(self._backend).__name__,
        )
        return self._backend.generate()

    @abstractmethod
    def generate_test_case(self) -> ImmutableList[str]:
        """Generate an immutable collection of inputs representing a test case.

        Returns:
            ImmutableList[str]: A tuple of valid inputs for the system under test.
        """


class GrammarBasedTestCaseGenerator(TestCaseGenerator):
    """A base class for test case generators using grammars.

    Test case generators are responsible for generating test cases
    for the system under test.

    Methods:
        generate_input: Generates a single input.
        generate_test_case: Generates a tuple of inputs representing a test case.
    """

    def __init__(self, grammar: Grammar, config: GeneratorConfig | None = None) -> None:
        """Initialize a TestCaseGenerator instance.

        Args:
            grammar (Grammar): The input grammar.
            config (GeneratorConfig): The configuration for the generator.
        """
        self._grammar = grammar
        if config is None:
            config = GeneratorConfig()
        backend = make_grammar_generator(grammar, config)
        super().__init__(backend)
        self.parser = self._init_parser()
        self.log.info("Initializing a TestCaseGenerator...")

    def _init_parser(self) -> ISLaSolver:
        return create_solver(
            grammar=self._grammar,
            formula="true",
            configuration=GeneratorConfig().solver_config,
        )

    def generate_test_case(self) -> ImmutableList[str]:  # noqa: D102
        return (self.generate_input(),)
