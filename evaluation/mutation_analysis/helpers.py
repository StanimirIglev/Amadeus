from collections import defaultdict
from pathlib import Path
from typing import TypedDict

# Dict mapping order to mutants, e.g., {"first-order": [1, 2], "second-order": [5]}
PerOrderMutantIDs = dict[str, list[int]]


class TargetAggregatedStats(TypedDict):
    """Holds aggregated statistics for a target."""

    total: float  # Average total mutants
    killed: float  # Average killed mutants
    time: float  # Average runtime
    ever_killed_mutants: PerOrderMutantIDs  # Mutants killed at least once
    always_survived_mutants: PerOrderMutantIDs  # Mutants never killed


# Type alias for aggregated stats across multiple targets
# Structure: {target_name: TargetAggregatedStats}
AggregatedStatsType = dict[str, TargetAggregatedStats]


class AnalysisStats:
    """Class to keep track of statistics for a mutation analysis campaign.

    This class can store per-order and per-mutant results, and compute summaries.

    Attributes:
        target_name: Name of the target program.
        order_stats: Dictionary of statistics keyed by mutation order,
            e.g. "first-order" -> {"killed": x, "total": y}
        mutant_records: Detailed record for each mutant by order.
            Structure: {order: {mutant_id: {'killed': bool, 'kills': [<kill_info>]}}}
    """

    def __init__(self, target_name: str) -> None:
        """Initialize the AnalysisStats object.

        Args:
            target_name: The name of the target program being analyzed.
        """
        self.target_name = target_name
        # Dictionary to hold stats based on mutation order,
        # e.g. {'first-order': {'killed': x, 'total': y}}
        self.order_stats: dict[str, dict[str, int]] = {}
        # Records: {order: {mutant_id: {'killed': bool, 'kills': [<kill_info>]}}}
        self.mutant_records: dict[str, dict[int, dict[str, bool | list[str]]]] = {}

    def record_mutant_result(
        self,
        order: str,
        mutant_id: int,
        killed: bool,
        kills: list[str],
    ) -> None:
        """Record the result of a single mutant.

        Args:
            order: The mutation order string (e.g., 'first-order').
            mutant_id: The ID of the mutant.
            killed: Whether or not the mutant was killed.
            kills: A list of kill descriptors, i.e. which tests caused it to be killed.
        """
        if order not in self.order_stats:
            self.order_stats[order] = {"killed": 0, "total": 0}
        if order not in self.mutant_records:
            self.mutant_records[order] = {}

        self.order_stats[order]["total"] += 1
        if killed:
            self.order_stats[order]["killed"] += 1

        self.mutant_records[order][mutant_id] = {"killed": killed, "kills": kills}

    def get_order_stats(self, order: str) -> dict[str, int]:
        """Get the stats for a specific mutation order."""
        return self.order_stats.get(order, {"killed": 0, "total": 0})

    def get_overall_stats(self) -> dict[str, int]:
        """Compute overall stats (across all mutation orders)."""
        total_mutants = sum(s["total"] for s in self.order_stats.values())
        total_killed = sum(s["killed"] for s in self.order_stats.values())
        return {"total": total_mutants, "killed": total_killed}

    def get_all_mutants_encountered_by_order(self) -> dict[str, set[int]]:
        """Return a dict mapping order to mutant IDs encountered in that order."""
        encountered: defaultdict[str, set[int]] = defaultdict(set)
        for order, records_in_order in self.mutant_records.items():
            for mutant_id in records_in_order:
                encountered[order].add(mutant_id)
        return dict(encountered)

    def get_all_killed_mutant_ids_by_order(self) -> dict[str, set[int]]:
        """Return a dict mapping order to a set of mutant IDs killed in that order."""
        killed_by_order: defaultdict[str, set[int]] = defaultdict(set)
        for order, records_in_order in self.mutant_records.items():
            for mutant_id, record in records_in_order.items():
                if record.get("killed") is True:  # Explicitly check for True
                    killed_by_order[order].add(mutant_id)
        return dict(killed_by_order)


def write_aggregated_summary(path: Path, final_stats: AggregatedStatsType) -> None:
    """Write the final summary to a file."""
    with path.open("w", encoding="utf-8") as f:
        f.write("FINAL AGGREGATED REPORT\n")
        f.write("=" * 50 + "\n\n")

        num_targets = len(final_stats)
        if num_targets > 0:
            # Calculate overall metrics based on the per-target averages.
            # This represents an average of the average performance per target.
            sum_avg_total_mutants = sum(s["total"] for s in final_stats.values())
            sum_avg_killed_mutants = sum(s["killed"] for s in final_stats.values())
            # Overall score based on these summed averages
            overall_mutation_score = (
                (sum_avg_killed_mutants / sum_avg_total_mutants * 100)
                if sum_avg_total_mutants > 0
                else 0
            )
            f.write(
                f"Sum of per-target average total mutants (across runs): {sum_avg_total_mutants:.2f}\n"
            )
            f.write(
                f"Sum of per-target average killed mutants (across runs): {sum_avg_killed_mutants:.2f}\n"
            )
            f.write(
                f"Overall mutation score (based on summed per-target averages): {overall_mutation_score:.2f}%\n\n"
            )
        else:
            f.write("No target data to summarize.\n\n")

        f.write(
            "Per-Target Detailed Statistics (numeric stats are averages per run):\n",
        )
        f.write("-" * 50 + "\n")
        for target_name, target_data in final_stats.items():
            avg_killed = target_data["killed"]
            avg_total = target_data["total"]
            avg_time = target_data["time"]
            ever_killed_mutants = target_data["ever_killed_mutants"]
            always_survived_mutants = target_data["always_survived_mutants"]

            avg_kill_rate = (avg_killed / avg_total * 100) if avg_total > 0 else 0.0
            f.write(
                f"Target `{target_name}`:\n"
                f"  - Avg Total Mutants: {avg_total:.2f}\n"
                f"  - Avg Mutants Killed: {avg_killed:.2f}\n"
                f"  - Avg Kill Rate: {avg_kill_rate:.2f}%\n"
                f"  - Avg Runtime: {avg_time:.2f}s\n",
            )

            if ever_killed_mutants:
                f.write("  - Mutants Killed (across any run):\n")
                has_any_killed = False
                for order, ids in sorted(ever_killed_mutants.items()):
                    if ids:
                        f.write(
                            f"    - {order.capitalize()}: {', '.join(map(str, ids))}\n",
                        )
                        has_any_killed = True
                if not has_any_killed:
                    f.write("    - None\n")
            else:
                f.write("  - Mutants Killed (across any run): None\n")

            if always_survived_mutants:
                f.write("  - Survivors (never killed in any run):\n")
                has_any_survivors = False
                for order, ids in sorted(always_survived_mutants.items()):
                    if ids:
                        f.write(
                            f"    - {order.capitalize()}: {', '.join(map(str, ids))}\n",
                        )
                        has_any_survivors = True
                if not has_any_survivors:
                    f.write(
                        "    - None (all mutants were killed at least once)\n",
                    )
            else:
                f.write("  - Survivors (never killed in any run): None\n")
            f.write("\n")
