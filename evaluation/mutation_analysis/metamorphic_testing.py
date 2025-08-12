from __future__ import annotations

from typing import TYPE_CHECKING

from base_mutation_analyzer import (
    MutationAnalyzer,
    ReportManager,
    run_mutation_analysis_experiment,
)

from amadeus.evaluators import MetamorphicEvaluator
from amadeus.generators import MetamorphicTestCaseGenerator
from amadeus.generators.generator_backend import GeneratorConfig
from amadeus.managers.metamorphic_test_manager import MetamorphicTestManager
from amadeus.typedefs import EvaluationResult, ISLaSolverConfig

if TYPE_CHECKING:
    from pathlib import Path

    from amadeus.typedefs import Grammar, ImmutableList


class MetamorphicMutationEvaluator(
    MutationAnalyzer[
        dict[int, list[EvaluationResult]],
        dict[int, list[EvaluationResult]],
    ],
):
    """Evaluator for metamorphic mutation analysis.

    This class extends BaseMutationAnalyzer to handle metamorphic relations
    and their evaluation.

    Attributes:
        input_grammar: Grammar for the input test cases.
        input_semantics: Semantics for the input test cases.
        output_grammar: Grammar for the output test cases.
        output_semantics: Semantics for the output test cases.
        metamorphic_relations: List of tuples containing input and output MRs.
        test_inputs: Dictionary mapping MR IDs to lists of generated test inputs.
        original_results: Results from running the original program for each MR.
    """

    output_grammar: Grammar
    output_semantics: str
    metamorphic_relations: list[tuple[str, str]]

    def _get_report_suffix(self) -> str:
        return "_metamorphic_mutation_analysis_report.txt"

    def _get_analysis_type(self) -> str:
        return "Metamorphic"

    def _get_report_header_info(self) -> str:
        return f"Metamorphic Relations Applied: {len(self.metamorphic_relations)}"

    def _initialize_specific_analyzer_components(self) -> None:
        grammars = self._load_attributes_from_module_file(
            file_path_suffix="_grammars",
            module_import_name="grammar",
            attribute_keys=[
                "input_grammar",
                "input_semantics",
                "output_grammar",
                "output_semantics",
            ],
        )
        self.input_grammar: Grammar = grammars["input_grammar"]
        self.input_semantics: str = grammars["input_semantics"]
        self.output_grammar: Grammar = grammars["output_grammar"]
        self.output_semantics: str = grammars["output_semantics"]

        self.metamorphic_relations = self._init_metamorphic_relations_list()
        self.test_inputs: dict[int, list[ImmutableList[str]]] = self._init_test_inputs()

        # Get baseline results from the original program
        self.original_results: dict[int, list[EvaluationResult]] = self.run_program(
            self.target_dir / f"{self.target_name}.py",
        )

    def _init_metamorphic_relations_list(self) -> list[tuple[str, str]]:
        loaded_mr_pairs: list[tuple[str, str]] = []
        mr_dir = self.target_dir / "metamorphic_relations"
        if not mr_dir.is_dir():
            return loaded_mr_pairs

        for mr_file_path in mr_dir.glob("*.py"):
            mr_module = self._load_module_from_file(mr_file_path.stem, mr_file_path)
            try:
                # Convention for MR consts: <target_name>_<I/O>_MR
                input_mr_attr_name = f"{self.target_name}_INPUT_MR".upper()
                output_mr_attr_name = f"{self.target_name}_OUTPUT_MR".upper()

                input_mr = getattr(mr_module, input_mr_attr_name)
                output_mr = getattr(mr_module, output_mr_attr_name)
                loaded_mr_pairs.append((input_mr, output_mr))
            except AttributeError as e:
                raise ImportError(
                    f"Missing MR in {mr_file_path}: {e.name}. "
                    f"Expected '{input_mr_attr_name}' and '{output_mr_attr_name}'.",
                ) from e
        return loaded_mr_pairs

    def _init_test_inputs(self) -> dict[int, list[ImmutableList[str]]]:
        """Generate test inputs for each MR."""
        test_inputs: dict[int, list[ImmutableList[str]]] = {}
        for i, (input_mr_str, _) in enumerate(self.metamorphic_relations):
            test_inputs[i] = []  # 'i' -> MR ID
            generator = MetamorphicTestCaseGenerator(
                self.input_grammar,
                self.input_semantics,
                input_mr_str,
                config=GeneratorConfig(
                    solver_config=ISLaSolverConfig(enable_optimized_z3_queries=True),
                ),
            )
            for _ in range(self.number_inputs):
                test_inputs[i].append(generator.generate_test_case())
        return test_inputs

    def run_program(
        self,
        program_path: Path,
    ) -> dict[int, list[EvaluationResult]]:
        """Run the target program and collect results for each MR.

        This method executes the target program with the generated test inputs
        and evaluates the results against the metamorphic relations.

        Args:
            program_path: Path to the target program file.

        Returns:
            dict[int, list[EvaluationResult]]:
                A dictionary mapping MR IDs to lists of EvaluationResult objects.
        """
        module = self._load_target_module(program_path)
        target_callable = getattr(module, self.target_name)
        runner = self.get_runner(target_callable)
        test_manager = MetamorphicTestManager([runner], timeout=1)

        evaluation_results: dict[int, list[EvaluationResult]] = {}
        for mr_id, test_cases in self.test_inputs.items():
            evaluation_results[mr_id] = []
            metamorphic_evaluator = MetamorphicEvaluator(
                self.output_grammar,
                self.output_semantics,
                self.metamorphic_relations[mr_id][1],  # Output MR
            )
            for test_case_pair in test_cases:
                test_results = test_manager.run_tests(test_case_pair)
                evaluation_results[mr_id].append(
                    metamorphic_evaluator.evaluate_results(test_results),
                )
        return evaluation_results

    def _evaluation_results_match(
        self,
        lhs: EvaluationResult,
        rhs: EvaluationResult,
    ) -> bool:
        # TODO: Do we need to compare more than just outcome and return code?
        return lhs.outcome == rhs.outcome and lhs.return_code == rhs.return_code

    def _compare_and_record_mutant_results(
        self,
        mutant_id: int,
        mutant_path: Path,
        mutant_results: dict[int, list[EvaluationResult]],
        order: str,
        reporter: ReportManager,
    ) -> None:
        killed = False
        mutant_kills = []  # Collects kill descriptions

        if len(mutant_results) != len(self.original_results):
            msg = (
                f"MR count mismatch for mutant {mutant_id} ({mutant_path.name}): "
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

        for mr_id, original_results_for_mr in self.original_results.items():
            if mr_id not in mutant_results:
                error_msg = f"MR ID {mr_id} missing in results for mutant {mutant_id} ({mutant_path.name})."
                reporter.log_mutant_error(mutant_id, order, error_msg)
                killed = True
                mutant_kills.append(error_msg)
                continue

            mutant_results_for_mr = mutant_results[mr_id]
            if len(mutant_results_for_mr) != len(original_results_for_mr):
                error_msg = (
                    f"Test case count mismatch for MR ID {mr_id}, mutant {mutant_id} ({mutant_path.name}): "
                    f"Original={len(original_results_for_mr)}, Mutant={len(mutant_results_for_mr)}."
                )
                reporter.log_mutant_error(mutant_id, order, error_msg)
                killed = True
                mutant_kills.append(error_msg)
                continue

            for i, original_eval in enumerate(original_results_for_mr):
                mutant_eval = mutant_results_for_mr[i]
                if not self._evaluation_results_match(original_eval, mutant_eval):
                    killed = True

                    source_input_str = str(original_eval.runs[0].result.input)
                    if len(original_eval.runs) == 1:
                        # The inputs used were identical.
                        followup_input_str = source_input_str
                    else:
                        followup_input_str = str(original_eval.runs[1].result.input)

                    kill_desc = (
                        f"MR-{mr_id + 1}, Test Case Index {i}: Discrepancy. "
                        f"Pair: (Source: {source_input_str}, Follow-up: {followup_input_str}). "
                        f"Original Outcome: {original_eval.outcome}, Mutant Outcome: {mutant_eval.outcome}."
                    )
                    mutant_kills.append(kill_desc)

        self.analysis_stats.record_mutant_result(
            order,
            mutant_id,
            killed,
            mutant_kills,
        )
        reporter.log_mutant_result(mutant_id, order, killed, mutant_kills)


def main() -> None:
    """Run the metamorphic mutation analysis experiment."""
    run_mutation_analysis_experiment(
        evaluator_class=MetamorphicMutationEvaluator,
        analysis_type_name="Metamorphic",
        default_output_dir_name="reports_metamorphic",
    )


if __name__ == "__main__":
    main()
