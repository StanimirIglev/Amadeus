from __future__ import annotations

import abc
import argparse
import importlib.util
import time
import traceback
from collections import defaultdict
from pathlib import Path
from typing import (
    TYPE_CHECKING,
    Any,
    ClassVar,
    Generic,
    TextIO,
    TypeVar,
)

from helpers import (
    AggregatedStatsType,
    AnalysisStats,
    PerOrderMutantIDs,
    TargetAggregatedStats,
    write_aggregated_summary,
)

if TYPE_CHECKING:
    import types
    from collections.abc import Callable

    from amadeus.runners import Runner
    from amadeus.typedefs import Grammar

OriginalResultsType = TypeVar("OriginalResultsType")
MutantResultsType = TypeVar("MutantResultsType")


class ReportManager:
    """Handles formatting and writing analysis reports."""

    def __init__(self, report_stream: TextIO, analysis_stats: AnalysisStats) -> None:
        """Initialize the ReportManager with a stream to write reports to.

        Args:
            report_stream: A file-like object to write the report to.
            analysis_stats: An AnalysisStats object to track statistics.
        """
        self.report_stream = report_stream
        self.analysis_stats = analysis_stats

    def write_initial_header(
        self,
        analysis_type_name: str,
        target_name: str,
        target_dir: Path,
        number_inputs: int,
        specific_info: str,
    ) -> None:
        """Write the initial header for the report.

        Args:
            analysis_type_name: Name of the analysis type (e.g., "Differential").
            target_name: Name of the target program being analyzed.
            target_dir: Directory where the target program is located.
            number_inputs: Number of inputs per test set (e.g., per MR).
            specific_info: Additional specific information for the report header.
        """
        self.report_stream.write(
            f"{analysis_type_name} Mutation Testing Report for {target_name}\n",
        )
        self.report_stream.write("=" * 50 + "\n\n")
        self.report_stream.write(f"Target Directory: {target_dir}\n")
        self.report_stream.write(
            f"Nr. inputs per run (either per MR or total inputs): {number_inputs}\n",
        )
        if specific_info:
            self.report_stream.write(specific_info + "\n")
        self.report_stream.write("\n")

    def start_order_section(self, order: str) -> None:
        """Start a new section in the report for a specific mutation order."""
        self.report_stream.write(f"Analyzing {order.upper()} mutants:\n")
        self.report_stream.write("-" * 50 + "\n")

    def log_mutant_testing_start(self, mutant_file_name: str, mutant_id: int) -> None:
        """Log the start of testing a specific mutant."""
        self.report_stream.write(f"Mutant '{mutant_file_name}' (ID: {mutant_id})\n")

    def log_mutant_result(
        self,
        mutant_id: int,
        order: str,
        killed: bool,
        kill_details: list[str],
    ) -> None:
        """Log the result of testing a mutant.

        This method writes a formatted message to the report stream indicating
        whether the mutant was killed or survived, along with any relevant details.

        Args:
            mutant_id: The ID of the mutant being reported.
            order: The mutation order (e.g., "first-order").
            killed: Whether the mutant was killed by any test.
            kill_details: A list of details about which tests killed the mutant.
        """
        if killed:
            self.report_stream.write(
                f"Mutant {mutant_id} (Order: {order}) was **KILLED** by:\n",
            )
            for kill_info in kill_details:
                self.report_stream.write(f"  - {kill_info}\n")
        else:
            self.report_stream.write(
                f"Mutant {mutant_id} (Order: {order}) **SURVIVED** all tests.\n",
            )
        self.report_stream.write("\n")

    def log_mutant_error(self, mutant_id: int, order: str, error_message: str) -> None:
        """Log an error encountered while processing a mutant."""
        self.report_stream.write(
            f"  [ERROR] Mutant {mutant_id} (Order: {order}) processing failed: {error_message}\n\n",
        )

    def write_order_summary(self, order: str) -> None:
        """Write a summary for the mutants of a specific order."""
        stats = self.analysis_stats.get_order_stats(order)
        killed = stats["killed"]
        total = stats["total"]
        kill_ratio = (killed / total * 100) if total > 0 else 0
        self.report_stream.write(
            f"Summary for {order.upper()} mutants: {killed}/{total} killed "
            f"({kill_ratio:.2f}% kill rate)\n\n",
        )

    def log_no_mutants_in_order(self) -> None:
        """Log that no mutants were found for a specific mutation order."""
        self.report_stream.write("No mutants found in this category.\n\n")

    def write_final_summary(self) -> None:
        """Write the final summary of the analysis results for a single run/target."""
        stats = self.analysis_stats.get_overall_stats()
        total_killed = stats["killed"]
        total_mutants = stats["total"]
        total_survived = total_mutants - total_killed
        kill_ratio = (total_killed / total_mutants * 100) if total_mutants > 0 else 0

        self.report_stream.write(
            "=" * 50 + "\nFINAL SUMMARY (for this run/target)\n" + "=" * 50 + "\n",
        )
        self.report_stream.write(f"Total mutants analyzed: {total_mutants}\n")
        self.report_stream.write(f"Total mutants killed: {total_killed}\n")
        self.report_stream.write(f"Total mutants survived: {total_survived}\n")
        self.report_stream.write(f"Overall mutation score: {kill_ratio:.2f}%\n\n")

        for order, order_s in self.analysis_stats.order_stats.items():
            killed = order_s["killed"]
            total = order_s["total"]
            kill_ratio = (killed / total * 100) if total > 0 else 0
            self.report_stream.write(
                f"{order.capitalize()} mutants: {killed}/{total} killed "
                f"({kill_ratio:.2f}% kill rate)\n",
            )


class MutationAnalyzer(abc.ABC, Generic[OriginalResultsType, MutantResultsType]):
    """Abstract base class for mutation analysis.

    This class defines the structure and common functionality for mutation analysis.
    By extending this class, you can create specific analyzers for different mutation
    types such as differential or metamorphic testing.

    Subclasses must implement the following methods:
        - _initialize_specific_analyzer_components:
            Initialize components specific to the analysis type.
        - _get_report_suffix: Return the suffix for the report filename.
        - _get_analysis_type: Return the display name of the analysis type.
        - _get_report_header_info: Return specific information for the report header.
        - run_program: Run the program (original or mutant) and get results.
        - _compare_and_record_mutant_results:
            Compare mutant results with original, record stats, and log to reporter.
    """

    MUTATION_ORDERS: ClassVar[list[str]] = [
        "first-order",
        "second-order",
        "third-order",
    ]

    def __init__(
        self,
        target_name: str,
        target_dir: Path,
        number_inputs: int = 10,
        report_file_path: Path | None = None,
    ) -> None:
        """Initialize the base mutation analyzer.

        Args:
            target_name: Name of the target program being analyzed.
            target_dir: Directory where the target program is located.
            number_inputs: Number of inputs per test set (e.g., per MR).
            report_file_path: Path to the file where the report will be saved.
        """
        self.target_name = target_name
        self.target_dir = target_dir
        self.number_inputs = number_inputs
        self.analysis_stats = AnalysisStats(target_name)

        # These must be set by the subclass's _initialize_specific_analyzer_components
        self.input_grammar: Grammar
        self.input_semantics: str
        self.test_inputs: Any  # NOTE: Type depends on subclass
        self.original_results: OriginalResultsType

        self._initialize_specific_analyzer_components()

        self.report_file_path = report_file_path or Path(
            f"{target_name}{self._get_report_suffix()}",
        )

    @abc.abstractmethod
    def _initialize_specific_analyzer_components(self) -> None:
        """Initialize components specific to the analysis type.

        This method MUST:
        1. Set self.input_grammar, self.input_semantics (and others if needed).
        2. Set self.test_inputs.
        3. Run the original program using self.run_program
           and store its output in self.original_results.
        """

    @abc.abstractmethod
    def _get_report_suffix(self) -> str:
        """Return the suffix for the report (e.g., '_differential_report.txt')."""

    @abc.abstractmethod
    def _get_analysis_type(self) -> str:
        """Return the display name of the analysis type (e.g., 'Differential')."""

    @abc.abstractmethod
    def _get_report_header_info(self) -> str:
        """Return specific information for the report header (e.g., MR count)."""

    def _load_module_from_file(
        self,
        module_name: str,
        file_path: Path,
    ) -> types.ModuleType:
        """Load a module from a specified file path."""
        if not file_path.exists():
            raise FileNotFoundError(f"Module file not found: {file_path}")
        if not file_path.is_file():
            raise ValueError(f"Path is not a file: {file_path}")

        spec = importlib.util.spec_from_file_location(module_name, str(file_path))
        if spec is None or spec.loader is None:
            raise ImportError(
                f"Could not create module spec for '{module_name}' from {file_path}",
            )
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)
        return module

    def _load_target_module(self, program_path: Path) -> types.ModuleType:
        """Load the target program module (original or mutant)."""
        return self._load_module_from_file(self.target_name, program_path)

    def _load_attributes_from_module_file(
        self,
        file_path_suffix: str,
        module_import_name: str,
        attribute_keys: list[str],
    ) -> dict[str, Any]:
        """Load specified attributes from a module file."""
        module_file_path = self.target_dir / f"{self.target_name}{file_path_suffix}.py"
        module = self._load_module_from_file(module_import_name, module_file_path)

        attributes = {}
        for key in attribute_keys:
            attr_name_original = f"{self.target_name}_{key}".upper()
            try:
                attributes[key] = getattr(module, attr_name_original)
            except AttributeError as e:
                raise AttributeError(
                    f"Attribute '{attr_name_original}' not found in {module_file_path}",
                ) from e
        return attributes

    def get_runner(self, target_callable: Callable[[Any], Any]) -> Runner[Any]:
        """Get a runner for the target callable."""
        runner_path = self.target_dir / f"{self.target_name}_runner.py"
        module = self._load_module_from_file("runner", runner_path)
        factory: Callable[[Callable[[Any], Any]], Runner[Any]] = module.get_runner
        return factory(target_callable)

    @abc.abstractmethod
    def run_program(self, program_path: Path) -> MutantResultsType:
        """Run the program (original or mutant) and get results."""

    @abc.abstractmethod
    def _compare_and_record_mutant_results(
        self,
        mutant_id: int,
        mutant_path: Path,
        mutant_results: MutantResultsType,
        order: str,
        reporter: ReportManager,
    ) -> None:
        """Compare mutant results with original, record stats, and log to reporter."""

    def _process_mutants_for_order(
        self,
        order: str,
        mutants_dir: Path,
        reporter: ReportManager,
    ) -> None:
        """Process mutants for a specific mutation order."""
        mutant_files = sorted(
            mutants_dir.glob("*.py"),
            key=lambda f: int(f.stem),
        )

        if not mutant_files:
            reporter.log_no_mutants_in_order()
            return

        for mutant_file_path in mutant_files:
            try:
                mutant_id = int(mutant_file_path.stem)
            except ValueError:
                print(
                    f"[WARNING] Skipping wrongly named mutant: {mutant_file_path.name}",
                )
                continue

            reporter.log_mutant_testing_start(mutant_file_path.name, mutant_id)
            try:
                mutant_results = self.run_program(mutant_file_path)
                self._compare_and_record_mutant_results(
                    mutant_id,
                    mutant_file_path,
                    mutant_results,
                    order,
                    reporter,
                )
            except Exception as e:
                error_msg = f"Processing mutant {mutant_id} ('{mutant_file_path.name}') encountered an error: {e}"
                print(f"[ERROR] {error_msg}")
                traceback.print_exc()
                reporter.log_mutant_error(mutant_id, order, str(e))

    def execute_analysis(self) -> None:
        """Execute the mutation analysis.

        This method orchestrates the analysis by:
        1. Initializing the report manager.
        2. Finding the mutants in the target directory.
        3. Processing each mutation order.
        4. Writing the final summary to the report.
        """
        mutants_root_dir = self.target_dir / "mutants"
        if not mutants_root_dir.is_dir():
            raise FileNotFoundError(
                f"Mutants root directory not found for '{self.target_name}'.",
            )

        with self.report_file_path.open("w", encoding="utf-8") as report_file:
            reporter = ReportManager(report_file, self.analysis_stats)
            reporter.write_initial_header(
                analysis_type_name=self._get_analysis_type(),
                target_name=self.target_name,
                target_dir=self.target_dir,
                number_inputs=self.number_inputs,
                specific_info=self._get_report_header_info(),
            )

            for order in self.MUTATION_ORDERS:
                order_dir = mutants_root_dir / order
                if not order_dir.is_dir():
                    # print(f"[DEBUG] Skipping order '{order}', directory not found: {order_dir}")
                    continue

                actual_mutants_dir = order_dir / "mutants"
                if not actual_mutants_dir.is_dir():
                    # print(f"[DEBUG] Skipping order '{order}', 'mutants' sub-directory not found: {actual_mutants_dir}")
                    continue

                reporter.start_order_section(order)
                self._process_mutants_for_order(order, actual_mutants_dir, reporter)
                reporter.write_order_summary(order)

            reporter.write_final_summary()

    def get_stats(self) -> AnalysisStats:
        """Get the analysis statistics."""
        return self.analysis_stats


def _parse_arguments(
    analysis_type_name: str,
    default_output_dir_name: str,
) -> argparse.Namespace:
    """Parse command-line arguments for the mutation analysis experiment."""
    parser = argparse.ArgumentParser(
        description=f"Run {analysis_type_name.lower()} mutation analysis.",
    )
    parser.add_argument(
        "--targets",
        nargs="+",
        type=str,
        required=True,
        help="Names of target programs (e.g., gcd, binary_search).",
    )
    parser.add_argument(
        "--base-dir",
        type=str,
        default="targets",
        help="Base directory where target programs are located. Default: 'targets/'.",
    )
    parser.add_argument(
        "--inputs",
        type=int,
        default=10,
        help="Number of test inputs to generate per test set. Default: 10.",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=default_output_dir_name,
        help=f"Directory to write reports to. Default: '{default_output_dir_name}/'.",
    )
    parser.add_argument(
        "--num-runs",
        type=int,
        default=1,
        help="Number of times to repeat the entire experiment. Default: 1.",
    )
    return parser.parse_args()


def _execute_single_target_analysis(
    args: argparse.Namespace,
    evaluator_class: type[MutationAnalyzer[Any, Any]],
    target_name: str,
    run_idx: int,
    run_dir: Path,
    analysis_type_name: str,
) -> dict[str, AnalysisStats | float] | None:
    """Execute mutation analysis for a single target within a single run."""
    target_dir_path = Path(args.base_dir) / target_name
    if not target_dir_path.is_dir():
        print(
            f"[WARNING] Target directory '{target_dir_path}' not found for target '{target_name}'. Skipping.",
        )
        return None

    report_filename = f"{target_name}_{analysis_type_name.lower()}_report.txt"
    report_path = run_dir / report_filename

    print(
        f"[INFO] Starting {analysis_type_name.lower()} analysis for '{target_name}' (run {run_idx}).\n"
        f"[INFO] Report will be at: {report_path.resolve()}\n",
    )

    try:
        start_time = time.time()
        evaluator = evaluator_class(
            target_name=target_name,
            target_dir=target_dir_path,
            number_inputs=args.inputs,
            report_file_path=report_path,
        )
        evaluator.execute_analysis()
        elapsed_time = time.time() - start_time

        print(
            f"[INFO] Analysis for '{target_name}' (run {run_idx}) completed in {elapsed_time:.2f}s.",
        )
        return {"stats": evaluator.get_stats(), "time": elapsed_time}
    except FileNotFoundError as e:
        print(
            f"[ERROR] Critical file/directory not found for '{target_name}' (run {run_idx}): {e}",
        )
    except ImportError as e:
        print(f"[ERROR] Module import failed for '{target_name}' (run {run_idx}): {e}")
    except Exception:
        print(
            f"[ERROR] Unexpected error during analysis for '{target_name}' (run {run_idx}):",
        )
        traceback.print_exc()
    return None


def _aggregate_run_data(
    runs_data: list[dict[str, dict[str, AnalysisStats | float]]],
    num_runs: int,
) -> AggregatedStatsType:
    """Aggregate statistics from all runs.

    Args:
        runs_data: List of dictionaries containing results from each run.
        num_runs: Total number of runs performed.

    Returns:
        AggregatedStatsType: A dictionary with aggregated statistics per target.
    """
    processed_targets: set[str] = set()

    # Union of all encountered mutants per order for each target
    # {target_name: {order: set_of_mutant_ids}}
    mutants_by_order: defaultdict[str, defaultdict[str, set[int]]] = defaultdict(
        lambda: defaultdict(set),
    )
    # Union of all killed mutants per order for each target
    # {target_name: {order: set_of_mutant_ids}}
    killed_mutants_by_order: defaultdict[str, defaultdict[str, set[int]]] = defaultdict(
        lambda: defaultdict(set),
    )

    # Aggregator for numeric stats
    numeric_aggregator: defaultdict[str, dict[str, float]] = defaultdict(
        lambda: {"killed": 0.0, "total": 0.0, "time": 0.0},
    )

    for run_results in runs_data:
        for target_name, result_info in run_results.items():
            processed_targets.add(target_name)
            stats = result_info["stats"]
            assert isinstance(stats, AnalysisStats)
            time_elapsed = result_info.get("time")
            assert isinstance(time_elapsed, (int, float))

            encountered_in_run = stats.get_all_mutants_encountered_by_order()
            for order, ids in encountered_in_run.items():
                mutants_by_order[target_name][order].update(ids)

            killed_in_run = stats.get_all_killed_mutant_ids_by_order()
            for order, ids in killed_in_run.items():
                killed_mutants_by_order[target_name][order].update(ids)

            overall_target_stats = stats.get_overall_stats()
            numeric_aggregator[target_name]["killed"] += overall_target_stats["killed"]
            numeric_aggregator[target_name]["total"] += overall_target_stats["total"]
            numeric_aggregator[target_name]["time"] += time_elapsed

    if not processed_targets:
        return {}

    final_stats: AggregatedStatsType = {}
    for target_name in processed_targets:
        summed_numeric_stats = numeric_aggregator[target_name]
        effective_num_runs = num_runs

        killed_for_target: PerOrderMutantIDs = {
            order: sorted(ids)
            for order, ids in killed_mutants_by_order[target_name].items()
            if ids
        }

        survivors_for_target: PerOrderMutantIDs = defaultdict(list)
        target_encountered = mutants_by_order[target_name]
        target_ever_killed = killed_mutants_by_order[target_name]

        for order, encountered_ids in target_encountered.items():
            killed_ids_in_order = target_ever_killed.get(order, set())
            survived_ids = encountered_ids - killed_ids_in_order
            if survived_ids:
                survivors_for_target[order] = sorted(survived_ids)

        always_survived_for_target = {
            order: ids for order, ids in survivors_for_target.items() if ids
        }

        target_result: TargetAggregatedStats = {
            "killed": summed_numeric_stats["killed"] / effective_num_runs,
            "total": summed_numeric_stats["total"] / effective_num_runs,
            "time": summed_numeric_stats["time"] / effective_num_runs,
            "ever_killed_mutants": killed_for_target,
            "always_survived_mutants": always_survived_for_target,
        }
        final_stats[target_name] = target_result

    return final_stats


def _prepare_output_directory(path_str: str) -> Path:
    """Create directory if it doesn't exist and returns Path object."""
    output_dir = Path(path_str)
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def run_mutation_analysis_experiment(
    evaluator_class: type[MutationAnalyzer[Any, Any]],
    analysis_type_name: str,
    default_output_dir_name: str,
) -> None:
    """Run a mutation analysis experiment."""
    args = _parse_arguments(analysis_type_name, default_output_dir_name)
    output_dir = _prepare_output_directory(args.output_dir)

    runs_data: list[dict[str, dict[str, AnalysisStats | float]]] = []

    for run_idx in range(1, args.num_runs + 1):
        print(
            f"\n[INFO] Starting {analysis_type_name.lower()} run {run_idx}/{args.num_runs}...",
        )
        run_specific_dir = _prepare_output_directory(str(output_dir / f"run_{run_idx}"))

        current_run_results: dict[str, dict[str, AnalysisStats | float]] = {}
        for target_name in args.targets:
            target_analysis_result = _execute_single_target_analysis(
                args,
                evaluator_class,
                target_name,
                run_idx,
                run_specific_dir,
                analysis_type_name,
            )
            if target_analysis_result:
                current_run_results[target_name] = target_analysis_result
        runs_data.append(current_run_results)

    if not runs_data and args.num_runs > 0:
        print("[INFO] No data collected from any run. Skipping final aggregation.")
        return

    final_aggregated_stats = _aggregate_run_data(runs_data, args.num_runs)

    if not final_aggregated_stats:
        print("[INFO] No final statistics to aggregate. Final report not generated.")
        return

    final_report_path = output_dir / "final_aggregated_report.txt"
    write_aggregated_summary(final_report_path, final_aggregated_stats)

    print("\n=======================================")
    print(f"All {analysis_type_name.lower()} runs completed.")
    print(f"Final aggregated report written to: {final_report_path.resolve()}")
    print("\n\n")

    if final_report_path.exists():
        with final_report_path.open(encoding="utf-8") as f:
            print(f.read())
    else:
        print(
            f"[WARNING] Final aggregated report not found at {final_report_path}.",
        )
