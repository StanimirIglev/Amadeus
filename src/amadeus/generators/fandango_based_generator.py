from fandango.framework import DerivationTree as FDTree

from amadeus.generators.generator_backend import (
    make_fandango_generator,
)
from amadeus.generators.test_case_generator import TestCaseGenerator
from amadeus.utils.grammar_utils import bnf_to_dict, build_pair_grammar, dict_to_bnf


class MetamorphicFandangoGenerator(TestCaseGenerator):
    """Generator for test cases using Fandango with metamorphic properties.

    This generator uses the Fandango framework to generate test cases that
    satisfy metamorphic properties.

    Methods:
        generate_input: Generates a single input.
        generate_test_case: Generates a tuple of inputs representing a test case.
    """

    def __init__(
        self,
        fan_grammar: str,
        semantic_constraints: list[str] | None = None,
        metamorphic_relations: list[str] | None = None,
    ) -> None:
        """Initialize a MetamorphicFandangoGenerator instance.

        Args:
            fan_grammar (str): The grammar for the Fandango generator.
            constraints (list[str]): The constraints for the Fandango generator.
        """
        self._grammar = fan_grammar
        self._semantic_constraints = semantic_constraints or []
        self.backend = make_fandango_generator(
            fan_grammar=self._grammar,
            constraints=self._semantic_constraints,
        )

        self._metamorphic_relations = (
            metamorphic_relations or []
        ) + self._semantic_constraints
        self._pair_grammar = dict_to_bnf(build_pair_grammar(bnf_to_dict(fan_grammar)))
        self.follow_up_generator = make_fandango_generator(
            fan_grammar=self._pair_grammar,
            constraints=self._metamorphic_relations,
        )

        self.parser = self.backend

    def generate_source(self) -> str:
        """Generate a source input.

        Returns:
            str: A valid source input for the system under test.
        """
        return self.generate_input()

    def generate_follow_ups(self, source_input: str) -> tuple[str]:
        raise NotImplementedError
