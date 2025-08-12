from __future__ import annotations

from typing import TYPE_CHECKING

from base_mutation_analyzer import (
    MutationAnalyzer,
    ReportManager,
    run_mutation_analysis_experiment,
)

from amadeus.evaluators import DifferentialEvaluator
from amadeus.generators import SemanticTestCaseGenerator
from amadeus.managers import GeneralTestManager
from amadeus.typedefs import EvaluationOutcome, TestResults

if TYPE_CHECKING:
    from pathlib import Path

    from amadeus.typedefs import Grammar, ImmutableList


class DifferentialMutationEvaluator(
    MutationAnalyzer[list[TestResults], list[TestResults]],
):
    """Evaluator for differential mutation analysis.

    This class extends BaseMutationAnalyzer to handle differential analysis
    by comparing the results of the original program against its mutants.

    Attributes:
        input_grammar: Grammar for the input test cases.
        input_semantics: Semantics for the input test cases.
        test_inputs: List of distinct test inputs generated from the input grammar.
        original_results: Results from running the original program.
    """

    def _get_report_suffix(self) -> str:
        return "_differential_mutation_analysis_report.txt"

    def _get_analysis_type(self) -> str:
        return "Differential"

    def _get_report_header_info(self) -> str:
        return ""

    def _initialize_specific_analyzer_components(self) -> None:
        grammars = self._load_attributes_from_module_file(
            file_path_suffix="_grammars",
            module_import_name="grammar",
            attribute_keys=["input_grammar", "input_semantics"],
        )
        self.input_grammar: Grammar = grammars["input_grammar"]
        self.input_semantics: str = grammars["input_semantics"]

        self.test_inputs: list[ImmutableList[str]] = self._init_test_inputs()

        # Get baseline results from the original program
        self.original_results: list[TestResults] = self.run_program(
            self.target_dir / f"{self.target_name}.py",
        )

    def _init_test_inputs(self) -> list[ImmutableList[str]]:
        """Generate a list of distinct test inputs."""
        generator = SemanticTestCaseGenerator(self.input_grammar, self.input_semantics)
        return [generator.generate_test_case() for _ in range(self.number_inputs)]

    def run_program(self, program_path: Path) -> list[TestResults]:
        """Run the program against each test input and collect results."""
        module = self._load_target_module(program_path)
        target_callable = getattr(module, self.target_name)
        runner = self.get_runner(target_callable)
        manager = GeneralTestManager([runner], timeout=1)
        return [manager.run_tests(test_case) for test_case in self.test_inputs]

    def _compare_and_record_mutant_results(
        self,
        mutant_id: int,
        mutant_path: Path,
        mutant_results: list[TestResults],
        order: str,
        reporter: ReportManager,
    ) -> None:
        killed = False
        mutant_kills = []  # Collects kill descriptions

        if len(mutant_results) != len(self.original_results):
            msg = (
                f"Result count mismatch for mutant {mutant_id} ({mutant_path.name}): "
                f"Original={len(self.original_results)}, Mutant={len(mutant_results)}."
            )
            reporter.log_mutant_error(mutant_id, order, msg)
            self.analysis_stats.record_mutant_result(
                order=order,
                mutant_id=mutant_id,
                killed=False,
                kills=[msg],
            )
            return

        differential_evaluator = DifferentialEvaluator()
        for i, original_result in enumerate(self.original_results):
            mutant_result = mutant_results[i]

            if not (len(original_result) == 1 and len(mutant_result) == 1):
                msg = (
                    f"Malformed TestResults structure for mutant {mutant_id} at "
                    f"index {i}. Original keys: {list(original_result.keys())}, "
                    f"Mutant keys: {list(mutant_result.keys())}."
                )
                reporter.log_mutant_error(mutant_id, order, msg)
                continue

            original_input_val = next(iter(original_result))
            mutant_input_val = next(iter(mutant_result))

            if original_input_val != mutant_input_val:
                msg = (
                    f"Input key mismatch at index {i} for mutant {mutant_id}: "
                    f"Original='{original_input_val}', Mutant='{mutant_input_val}'."
                )
                reporter.log_mutant_error(mutant_id, order, msg)
                continue

            inp = original_input_val
            original_execs = original_result[inp]
            mutant_execs = mutant_result[inp]

            if not (len(original_execs) == 1 and len(mutant_execs) == 1):
                msg = (
                    f"Execution count mismatch for input '{inp}', mutant {mutant_id}: "
                    f"Original={len(original_execs)}, Mutant={len(mutant_execs)}."
                )
                reporter.log_mutant_error(mutant_id, order, msg)
                continue

            original_execution = original_execs[0]
            mutant_execution = mutant_execs[0]

            eval_results = differential_evaluator.evaluate_results(
                {inp: [original_execution, mutant_execution]},
            )

            if eval_results.outcome != EvaluationOutcome.PASS:
                killed = True
                mutant_kills.append(
                    f"Input '{inp}' -> Discrepancy: "
                    f"Orig(Outcome='{original_execution.result.outcome}', "
                    f"Output='{original_execution.result.output}') vs "
                    f"Mutant(Outcome='{mutant_execution.result.outcome}', "
                    f"Output='{mutant_execution.result.output}')",
                )

        self.analysis_stats.record_mutant_result(order, mutant_id, killed, mutant_kills)
        reporter.log_mutant_result(mutant_id, order, killed, mutant_kills)


def main() -> None:
    """Run the differential mutation analysis experiment."""
    run_mutation_analysis_experiment(
        evaluator_class=DifferentialMutationEvaluator,
        analysis_type_name="Differential",
        default_output_dir_name="reports_differential",
    )


if __name__ == "__main__":
    main()
