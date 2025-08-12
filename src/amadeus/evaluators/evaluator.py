from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from isla.solver import SemanticError

from amadeus.constants import SEPARATOR
from amadeus.typedefs import (
    EvaluationOutcome,
    EvaluationResult,
    Execution,
    Grammar,
    ISLaFml,
    ISLaSolverConfig,
    Parser,
    ReturnCode,
    TestResults,
)
from amadeus.utils import logger
from amadeus.utils.grammar_utils import (
    create_combined_grammar,
    create_input_output_grammar,
    create_output_output_grammar,
)
from amadeus.utils.isla_helpers import create_solver
from amadeus.utils.timeout import timeout

if TYPE_CHECKING:
    from collections.abc import Callable

    from isla.derivation_tree import DerivationTree

# TODO: Consider the following implementation improvements(?) / options:
# - Template method in the Evaluator class for the evaluation process. -> # TODO
# - Variable evaluators for different evaluation strategies - using a
# decorator pattern to build concrete evaluators.
# - Evaluators use chains of checkers to validate the results. Think
# about the chain of responsibility pattern. Each checker is a handler
# that checks a specific condition. Concrete evaluators build chains of
# checkers to apply specific evaluation strategies.


class Evaluator(ABC):
    """Abstract base class for evaluators.

    Evaluators are responsible for assessing the outputs of the system under test.

    Attributes:
        timeout (int): The timeout (in seconds) for a single input evaluation.

    Methods:
        outcomes_match: Given a list of runs, determines if the outcomes match.
        identical_outputs:
            Given a list of runs, determines if the outputs are identical.
        validate_outputs:
            Given a list of runs and a check function, validates the outputs.
        evaluate_results: Evaluates the results of the test runs.
    """

    def __init__(self, timeout: int = 60) -> None:
        """Initialize an Evaluator instance.

        Args:
            timeout (int, optional): The timeout (in seconds)
                for a single input evaluation. Defaults to 30.
        """
        self.timeout = timeout
        self.log = logger.get_logger(type(self).__name__)
        self.log.info("Initializing %s.", type(self).__name__)

    def _flatten_results(self, results: TestResults) -> list[Execution]:
        """Flattens the results of the test runs by extracting the executions.

        Args:
            results (TestResults): The results to be flattened.

        Returns:
            list[Execution]: A list of test executions.
        """
        runs: list[Execution] = []
        for executions in results.values():
            runs.extend(executions)
        return runs

    def _create_evaluation_result(
        self,
        outcome: EvaluationOutcome,
        return_code: ReturnCode,
        runs: list[Execution],
    ) -> EvaluationResult:
        """Create an evaluation result.

        Args:
            outcome (EvaluationOutcome): The outcome of the evaluation.
            return_code (ReturnCode): The return code of the evaluation.
            runs (list[Execution]): A list of test executions.

        Returns:
            EvaluationResult: The evaluation result.
        """
        return EvaluationResult(outcome, return_code, runs)

    def _run_checks(
        self,
        runs: list[Execution],
        checks: list[tuple[Callable[..., bool], ReturnCode]],
    ) -> EvaluationResult:
        """Run a series of checks on the runs.

        Args:
            runs (list[Execution]): A list of runs to check.
            checks (list[tuple[Callable[..., bool], ReturnCode]]):
                A list of tuples containing a check func and its associated return code.

        Returns:
            EvaluationResult: The result of the evaluation.
        """
        for check_fn, return_code in checks:
            try:
                if not check_fn(runs):
                    return self._create_evaluation_result(
                        EvaluationOutcome.FAIL,
                        return_code,
                        runs,
                    )
            except Exception as e:  # noqa: PERF203
                # TODO: Do we really want to catch everything?
                self.log.error("%s raised %s", check_fn.__name__, e)
                return self._create_evaluation_result(
                    EvaluationOutcome.FAIL,
                    return_code,
                    runs,
                )
        return self._create_evaluation_result(
            EvaluationOutcome.PASS,
            ReturnCode.SUCCESS,
            runs,
        )

    def _outcomes_match(self, runs: list[Execution]) -> bool:
        """Determine if the outcomes of the runs match.

        Args:
            runs (list[Execution]): A list of runs to check.

        Returns:
            bool: True if the outcomes match, False otherwise.
        """
        self.log.debug("Checking outcome consistency.")
        if not runs:
            return False
        return all(run.result.outcome == runs[0].result.outcome for run in runs)

    def _identical_outputs(self, runs: list[Execution]) -> bool:
        """Determine if the outputs of the runs are identical.

        Args:
            runs (list[Execution]): A list of runs to check.

        Returns:
            bool: True if the outputs are identical, False otherwise.
        """
        self.log.debug("Checking output identity.")
        return len({run.result.output for run in runs}) == 1

    def _validate_outputs(
        self,
        runs: list[Execution],
        check: Callable[[DerivationTree | str], bool],
    ) -> bool:
        """Validate the outputs of the runs using the given check function.

        Args:
            runs (list[Execution]): A list of runs to check.
            check (Callable[[DerivationTree  |  str], bool]):
                A function that validates a single output.

        Returns:
            bool: True if all outputs are valid or None, False otherwise.
        """
        self.log.debug("Validating the outputs.")
        outputs = [run.result.output for run in runs]
        if all(output is None for output in outputs):
            # All outputs are None, i.e., all executions did not produce any output.
            # TODO: We should probably check whether, e.g., exceptions match.
            return True
        if any(output is None for output in outputs):
            # Some outputs are None, i.e., some executions did not produce any output.
            return False
        try:
            with timeout(self.timeout):
                return all(map(check, outputs))
        except TimeoutError as e:
            self.log.error("Timeout while validating outputs: %s", e)
            return False

    @abstractmethod
    def evaluate_results(self, results: TestResults) -> EvaluationResult:
        """Evaluate the results of the test runs.

        Args:
            results (TestResults): The results to be evaluated.

        Returns:
            EvaluationResult: The result of the evaluation.
        """

    @property
    def parser(self) -> Parser | None:
        """Get the parser used by the evaluator.

        Returns:
            Parser: The parser used by the evaluator.
        """
        parser = getattr(self, "_parser", None)
        if parser is None:
            return None
        assert isinstance(parser, Parser)
        return parser

    @parser.setter
    def parser(self, parser: Parser) -> None:
        """Set a parser for the evaluator.

        Args:
            parser (Parser): The parser to set.
        """
        self.log.debug("Setting parser %s.", type(parser).__name__)
        self._parser = parser


class MetamorphicEvaluator(Evaluator):
    """Evaluator for metamorphic relations over system outputs.

    This evaluator checks the syntactic and semantic correctness of the outputs.
    Additionally, it checks whether the outputs satisfy the metamorphic relations.

    Methods:
        verify_metamorphic_properties: Verifies the metamorphic properties.
        evaluate_results: Evaluates the results of the test runs.
    """

    def __init__(
        self,
        grammar: Grammar,
        semantic_constraints: ISLaFml = "true",
        metamorphic_relations: ISLaFml = "true",
        timeout: int = 60,
        isla_solver_config: ISLaSolverConfig = ISLaSolverConfig(),
    ) -> None:
        """Initialize a MetamorphicEvaluator instance.

        Args:
            grammar (Grammar): The output grammar.
            semantic_constraints (ISLaFml, optional): Semantic constraints on the
                outputs as ISLa formulas over the output grammar. Defaults to "true".
            metamorphic_relations (ISLaFml, optional): MRs of the outputs
                as ISLa formulas over the input and output grammars. Defaults to "true".
            timeout (int, optional): The timeout (in seconds)
                for a single input evaluation. Defaults to 60.
            isla_solver_config (ISLaSolverConfig, optional):
                Configuration for the ISLa solver.
        """
        super().__init__(timeout)
        self.output_checker = create_solver(
            grammar=grammar,
            formula=semantic_constraints,
            configuration=isla_solver_config,
        )
        self.metamorphic_checker = create_solver(
            grammar=create_output_output_grammar(grammar),
            formula=metamorphic_relations,
            configuration=isla_solver_config,
        )

    def _verify_metamorphic_properties(self, runs: list[Execution]) -> bool:
        """Verify the metamorphic properties of the outputs.

        Args:
            runs (list[Execution]): A list of runs to check.

        Returns:
            bool: True if the outputs satisfy the metamorphic properties,
                False otherwise.
        """
        self.log.debug("Verifying metamorphic properties.")
        if len(runs) != 2:
            # In this case, the input is the same for both executions.
            return True
        try:
            out1, out2 = [r.result.output for r in runs]
            return bool(
                self.metamorphic_checker.check(
                    f"{out1}{SEPARATOR}{out2}",
                ),
            )
        except (SyntaxError, SemanticError):
            # If the check raises a SyntaxError or SemanticError,
            # we assume the metamorphic properties are not satisfied.
            return False

    def evaluate_results(self, results: TestResults) -> EvaluationResult:  # noqa: D102
        # TODO: Use timeout!
        runs = self._flatten_results(results)
        checks = [
            (self._outcomes_match, ReturnCode.OUTCOME_ERROR),
            (
                lambda r: self._validate_outputs(r, self.output_checker.check),
                ReturnCode.VALIDITY_ERROR,
            ),
            (self._verify_metamorphic_properties, ReturnCode.METAMORPHIC_ERROR),
        ]
        return self._run_checks(runs, checks)


class DifferentialEvaluator(Evaluator):
    """Evaluator for traditional differential testing with output identity.

    This evaluator checks whether all outputs are identical.

    Methods:
        evaluate_results: Evaluates the results of the test runs.
    """

    def evaluate_results(self, results: TestResults) -> EvaluationResult:  # noqa: D102
        # TODO: Use timeout!
        runs = self._flatten_results(results)
        checks = [
            (self._outcomes_match, ReturnCode.OUTCOME_ERROR),
            (self._identical_outputs, ReturnCode.DIFFERENTIAL_ERROR),
        ]
        return self._run_checks(runs, checks)


class IOEvaluator(Evaluator):
    """Evaluator for assessing the correctness of the outputs in relation to the inputs.

    This evaluator checks the syntactic and semantic correctness of the outputs.
    Additionally, input-ouput constraints are specified, it checks whether these hold.

    Methods:
        verify_io_properties: Verifies the input-output properties of the outputs.
        evaluate_results: Evaluates the results of the test runs.
    """

    def __init__(
        self,
        input_grammar: Grammar,
        output_grammar: Grammar,
        semantic_constraints: ISLaFml = "true",
        io_relations: ISLaFml = "true",
        timeout: int = 60,
    ) -> None:
        """Initialize an IOEvaluator instance.

        Args:
            input_grammar (Grammar): The input grammar.
            output_grammar (Grammar): The output grammar.
            semantic_constraints (ISLaFml, optional): Semantic constraints on the
                outputs as ISLa formulas over the output grammar. Defaults to "true".
            io_relations (ISLaFml, optional): Input-output relations
                as ISLa formulas over the input and output grammars. Defaults to "true".
            timeout (int, optional): The timeout (in seconds)
                for a single input evaluation. Defaults to 60.
        """
        super().__init__(timeout)
        # TODO: Should we allow users to define the configuration?
        solver_config = ISLaSolverConfig()
        self.output_checker = create_solver(
            grammar=output_grammar,
            formula=semantic_constraints,
            configuration=solver_config,
        )
        self.io_checker = create_solver(
            grammar=create_input_output_grammar(input_grammar, output_grammar),
            formula=io_relations,
            configuration=solver_config,
        )

    def _verify_io_properties(self, runs: list[Execution]) -> bool:
        """Verify the input-output properties of the outputs.

        Args:
            runs (list[Execution]): A list of runs to check.

        Returns:
            bool: True if the input-output properties hold, False otherwise.
        """
        self.log.debug("Verifying input-output properties.")
        for run in runs:
            if not self.io_checker.check(
                f"{run.result.input}{SEPARATOR}{run.result.output}",
            ):
                return False
        return True

    def evaluate_results(self, results: TestResults) -> EvaluationResult:  # noqa: D102
        runs = self._flatten_results(results)
        checks = [
            (self._outcomes_match, ReturnCode.OUTCOME_ERROR),
            (
                lambda r: self._validate_outputs(r, self.output_checker.check),
                ReturnCode.VALIDITY_ERROR,
            ),
            (self._verify_io_properties, ReturnCode.IO_ERROR),
        ]
        return self._run_checks(runs, checks)


class CrossOutputEvaluator(Evaluator):
    """Evaluator for assessing the correctness of pairs of outputs.

    This evaluator checks the syntactic and semantic correctness of the outputs.
    Additionally, it checks whether the outputs satisfy
    the specified cross-output relations. It can be used as an advanced form
    of differential testing, where the outputs are compared
    based on their semantic properties.

    Methods:
        verify_cross_output_relations:
            Verifies the cross-output relations of the outputs.
        evaluate_results: Evaluates the results of the test runs.
    """

    def __init__(
        self,
        ref_grammar: Grammar,
        target_grammar: Grammar,
        ref_semantic_constraints: ISLaFml = "true",
        target_semantic_constraints: ISLaFml = "true",
        cross_output_relations: ISLaFml = "true",
        timeout: int = 60,
    ) -> None:
        """Initialize a CrossOutputEvaluator instance.

        Args:
            ref_grammar (Grammar): An output grammar for the reference system.
            target_grammar (Grammar): An output grammar for the target system.
            ref_semantic_constraints (ISLaFml, optional): Semantic properties of
                the outputs of the reference system as ISLa formula. Defaults to "true".
            target_semantic_constraints (ISLaFml, optional): Semantic properties of
                the outputs of the target system as ISLa formula. Defaults to "true".
            cross_output_relations (ISLaFml, optional): Relations of the outputs
                of the reference and target systems as ISLa formula. Defaults to "true".
            timeout (int, optional): The timeout (in seconds)
                for a single input evaluation. Defaults to 60.
        """
        super().__init__(timeout)
        solver_config = ISLaSolverConfig()
        self.reference_checker = create_solver(
            grammar=ref_grammar,
            formula=ref_semantic_constraints,
            configuration=solver_config,
        )
        self.target_checker = create_solver(
            grammar=target_grammar,
            formula=target_semantic_constraints,
            configuration=solver_config,
        )
        self.cross_output_checker = create_solver(
            grammar=create_combined_grammar(ref_grammar, target_grammar),
            formula=cross_output_relations,
            configuration=solver_config,
        )

    def _verify_cross_output_relations(self, runs: list[Execution]) -> bool:
        """Verify the cross-output relations of the outputs.

        Args:
            runs (list[Execution]): A list of runs to check.

        Returns:
            bool: True if the cross-output relations hold, False otherwise.
        """
        self.log.debug("Verifying cross-output relations.")
        if len(runs) != 2:
            return False
        out1, out2 = runs[0].result.output, runs[1].result.output
        try:
            with timeout(self.timeout):
                return bool(
                    self.cross_output_checker.check(
                        f"{out1}{SEPARATOR}{out2}",
                    ),
                )
        except (SyntaxError, SemanticError):
            # If the check raises a SyntaxError or SemanticError,
            # we assume the cross-output relations are not satisfied.
            return False
        except TimeoutError as e:
            self.log.error("Timeout while verifying cross-output relations: %s", e)
            return False

    def evaluate_results(self, results: TestResults) -> EvaluationResult:  # noqa: D102
        runs = self._flatten_results(results)
        checks = [
            (self._outcomes_match, ReturnCode.OUTCOME_ERROR),
            (
                lambda rs: self._validate_outputs(
                    [rs[0]],
                    self.reference_checker.check,
                ),
                ReturnCode.VALIDITY_ERROR,
            ),
            (
                lambda rs: self._validate_outputs([rs[1]], self.target_checker.check),
                ReturnCode.VALIDITY_ERROR,
            ),
            (self._verify_cross_output_relations, ReturnCode.DIFFERENTIAL_ERROR),
        ]
        return self._run_checks(runs, checks)
