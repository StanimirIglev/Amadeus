from isla.solver import (
    DerivationTree,
    ISLaSolver,
    Nothing,
    Some,
)

# from isla.repair_solver import RepairSolver
from amadeus.typedefs import Grammar, ISLaFml, ISLaSolverConfig


def create_solver(
    grammar: Grammar,
    formula: ISLaFml,
    configuration: ISLaSolverConfig,
    initial_tree: DerivationTree | None = None,
) -> ISLaSolver:
    """Create an ISLa solver instance based on the provided configuration.

    Args:
        grammar (Grammar): The grammar to be used by the solver.
        formula (ISLaFml): The formula to be used by the solver.
        configuration (ISLaSolverConfig): The configuration settings for the solver.
        initial_tree (DerivationTree | None, optional): An initial derivation tree
            to start the solving process. If None, the solver starts with an empty tree.

    Returns:
        ISLaSolver: An instance of ISLaSolver configured with the provided parameters.
    """
    return ISLaSolver(
        grammar=grammar,
        formula=formula,
        initial_tree=Some(initial_tree) if initial_tree else Nothing,
        structural_predicates=set(configuration.structural_predicates),
        semantic_predicates=set(configuration.semantic_predicates),
        max_number_free_instantiations=configuration.max_number_free_instantiations,
        max_number_smt_instantiations=configuration.max_number_smt_instantiations,
        max_number_tree_insertion_results=configuration.max_number_tree_insertion_results,
        enforce_unique_trees_in_queue=configuration.enforce_unique_trees_in_queue,
        timeout_seconds=configuration.timeout_seconds,
        global_fuzzer=configuration.global_fuzzer,
        fuzzer_factory=configuration.fuzzer_factory,
        predicates_unique_in_int_arg=configuration.predicates_unique_in_int_arg,
        tree_insertion_methods=configuration.tree_insertion_methods,
        activate_unsat_support=configuration.activate_unsat_support,
        grammar_unwinding_threshold=configuration.grammar_unwinding_threshold,
        enable_optimized_z3_queries=configuration.enable_optimized_z3_queries,
    )
