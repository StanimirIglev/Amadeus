from isla.solver import ISLaSolver

from amadeus.generators.generator_backend import (
    GeneratorConfig,
    make_grammar_generator,
    make_solver_generator,
)
from amadeus.generators.test_case_generator import TestCaseGenerator
from amadeus.typedefs import Grammar, ImmutableList, ISLaFml
from amadeus.utils.isla_helpers import create_solver


class SemanticTestCaseGenerator(TestCaseGenerator):
    """Generator for test cases with semantic constraints.

    If semantic constraints are provided, the generator will use an ISLaSolver
    to generate inputs that satisfy the constraints. Otherwise, it will use
    a GrammarFuzzer to generate random inputs.

    Methods:
        generate_input: Generates a single input.
        generate_test_case: Generates a tuple of inputs representing a test case.
    """

    def __init__(
        self,
        grammar: Grammar,
        semantic_constraints: ISLaFml = "true",
        config: GeneratorConfig | None = None,
    ) -> None:
        """Initialize a SemanticTestCaseGenerator instance.

        Args:
            grammar (Grammar): The input grammar.
            config (GeneratorConfig): The configuration for the generator.
            semantic_constraints (ISLaFml, optional): The semantic constraints.
                Defaults to "true".
        """
        self._grammar = grammar
        self._semantic_constraints = semantic_constraints
        if config is None:
            config = GeneratorConfig()
        self._config = config
        if semantic_constraints == "true":
            backend = make_grammar_generator(grammar, config)
        else:
            backend = make_solver_generator(
                grammar,
                semantic_constraints,
                config,
            )
        super().__init__(backend)
        self.parser = self._init_parser()

    def _init_parser(self) -> ISLaSolver:
        if isinstance(self._backend, ISLaSolver):
            return self._backend
        return create_solver(
            grammar=self._grammar,
            formula=self._semantic_constraints,
            configuration=self._config.solver_config,
        )

    def generate_test_case(self) -> ImmutableList[str]:  # noqa: D102
        o = self.generate_input()
        return (o,)
