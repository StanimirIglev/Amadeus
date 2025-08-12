from collections.abc import Callable
from typing import TypeVar

from amadeus.builder import TestBotBuilder
from amadeus.evaluators import DifferentialEvaluator, MetamorphicEvaluator
from amadeus.evaluators.evaluator import CrossOutputEvaluator
from amadeus.framework import TestDirector
from amadeus.generators import MetamorphicTestCaseGenerator, SemanticTestCaseGenerator
from amadeus.managers import DifferentialTestManager, MetamorphicTestManager
from amadeus.runners import Runner
from amadeus.typedefs import Grammar, ISLaFml

T = TypeVar("T")


class TestBotFactory:
    """Factory class for creating instances of TestDirector with common setups.

    The TestBotFactory provides static methods to quickly create
    TestDirector instances for commonly used configurations, leveraging the
    TestBotBuilder internally.

    Methods:
        create_default_differential_test_bot: Creates a default differential test bot.
        create_default_metamorphic_test_bot: Creates a default metamorphic test bot.
    """

    @staticmethod
    def create_default_differential_test_bot(
        targets: list[Runner[T]],
        input_grammar: Grammar,
        input_constraints: ISLaFml = "true",
        input_processor: Callable[[str], str] = lambda x: x,
        output_processor: Callable[[str | None], str | None] = lambda x: x,
    ) -> TestDirector:
        """Create a default differential test bot with common settings.

        Args:
            targets (list[Runner]): A list of runners for the target programs.
            input_grammar (Grammar): The input grammar used for generating test cases.
            input_constraints (ISLaFml, optional):
                An ISLa formula defining input constraints. Defaults to "true".
            input_processor (Callable[[str], str], optional):
                A function to process inputs before testing.
            output_processor (Callable[[str | None], str | None], optional):
                A function to process outputs before evaluation.

        Returns:
            TestDirector: A configured TestDirector instance for differential testing.
        """
        builder = TestBotBuilder()
        return (
            builder.set_test_case_generator(
                SemanticTestCaseGenerator(input_grammar, input_constraints),
            )
            .set_test_manager(DifferentialTestManager(targets))
            .set_evaluator(DifferentialEvaluator())
            .set_input_processor(input_processor)
            .set_output_processor(output_processor)
            .build()
        )

    @staticmethod
    def create_semantic_differential_test_bot(
        input_grammar: Grammar,
        targets: list[Runner[T]],
        reference_grammar: Grammar,
        target_grammar: Grammar,
        equivalence_relation: ISLaFml,
        input_constraints: ISLaFml = "true",
        input_processor: Callable[[str], str] = lambda x: x,
        output_processor: Callable[[str | None], str | None] = lambda x: x,
    ) -> TestDirector:
        """Create a semantic differential test bot with specific configurations.

        Args:
            input_grammar (Grammar): The grammar for generating input test cases.
            targets (list[Runner]): A list of runners for the target programs.
            equivalence_relation (ISLaFml): An ISLa formula defining the equivalence relation.
            input_constraints (ISLaFml, optional):
                An ISLa formula defining input constraints. Defaults to "true".
            input_processor (Callable[[str], str], optional):
                A function to process inputs before testing.
            reference_grammar (Grammar | None, optional):
                The grammar for reference outputs. Defaults to None.
            target_grammar (Grammar | None, optional):
                The grammar for target outputs. Defaults to None.
            output_processor (Callable[[str | None], str | None], optional):
                A function to process outputs before evaluation.

        Returns:
            TestDirector: A configured TestDirector instance for semantic differential testing.
        """
        builder = TestBotBuilder()
        return (
            builder.set_test_case_generator(
                SemanticTestCaseGenerator(
                    input_grammar,
                    input_constraints,
                ),
            )
            .set_test_manager(DifferentialTestManager(targets))
            .set_evaluator(
                CrossOutputEvaluator(
                    ref_grammar=reference_grammar,
                    target_grammar=target_grammar,
                    cross_output_relations=equivalence_relation,
                ),
            )
            .set_input_processor(input_processor)
            .set_output_processor(output_processor)
            .build()
        )

    @staticmethod
    def create_default_metamorphic_test_bot(
        target: Runner[T],
        input_grammar: Grammar,
        input_transformation: ISLaFml,
        output_grammar: Grammar,
        metamorphic_relations: ISLaFml,
        input_constraints: ISLaFml = "true",
        output_constraints: ISLaFml = "true",
        input_processor: Callable[[str], str] = lambda x: x,
        output_processor: Callable[[str | None], str | None] = lambda x: x,
    ) -> TestDirector:
        """Create a default metamorphic test bot with common settings.

        Args:
            target (Runner): A runner for the target program.
            input_grammar (Grammar): The input grammar used for generating test cases.
            input_transformation (ISLaFml): An ISLa fml defining input transformations.
            output_grammar (Grammar): The output grammar used for evaluating results.
            metamorphic_relations (ISLaFml): An ISLa fml defining metamorphic relations.
            input_constraints (Optional[ISLaFml]):
                An ISLa fml defining input constraints. Defaults to "true".
            output_constraints (Optional[ISLaFml]):
                An ISLa formula defining output constraints. Defaults to "true".
            input_processor (Callable[[str], str], optional):
                A function to process inputs before testing.
            output_processor (Callable[[str | None], str | None], optional):
                A function to process outputs before evaluation.

        Returns:
            TestDirector: A configured TestDirector instance for metamorphic testing.
        """
        builder = TestBotBuilder()
        return (
            builder.set_test_case_generator(
                MetamorphicTestCaseGenerator(
                    input_grammar,
                    input_constraints,
                    input_transformation,
                ),
            )
            .set_test_manager(MetamorphicTestManager([target]))
            .set_evaluator(
                MetamorphicEvaluator(
                    output_grammar,
                    output_constraints,
                    metamorphic_relations,
                ),
            )
            .set_input_processor(input_processor)
            .set_output_processor(output_processor)
            .build()
        )
