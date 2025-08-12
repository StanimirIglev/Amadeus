import random
from collections import deque

from isla.derivation_tree import DerivationTree

from amadeus.constants import FOLLOWUP_INPUT_NT, SEPARATOR, SOURCE_INPUT_NT
from amadeus.generators.generator_backend import GeneratorConfig
from amadeus.generators.semantic_test_case_generator import SemanticTestCaseGenerator
from amadeus.typedefs import Grammar, ImmutableList, ISLaFml
from amadeus.utils.formula_transformer import create_pair_formula
from amadeus.utils.grammar_utils import build_pair_grammar
from amadeus.utils.isla_helpers import create_solver


class MetamorphicTestCaseGenerator(SemanticTestCaseGenerator):
    """Generator for test cases with metamorphic relations.

    If a formula depicting metamorphic relation over the inputs is provided,
    the generator will use an ISLaSolver to generate inputs that satisfy it.
    Additionally, one could supply semantic constraints to further restrict
    the inputs. If no constraints are provided, the generator will use a
    GrammarFuzzer to generate random inputs.

    Methods:
        generate_input: Generates a single input.
        generate_source: Generates a source input.
        generate_follow_up: Generates a follow-up input based on a source input.
        generate_test_case: Generates a tuple of inputs representing a test case.
    """

    def __init__(
        self,
        grammar: Grammar,
        semantic_constraints: ISLaFml = "true",
        metamorphic_relations: ISLaFml = "true",
        config: GeneratorConfig | None = None,
        follow_ups_per_source: int = 5,
        reuse_follow_ups: bool = True,
        max_tries_inputgen: int = 10,
        max_cache_size: int = 100,
        max_sources_size: int = 100,
        use_cache_ratio: float = 0.5,
        use_sources_ratio: float = 0.5,
    ) -> None:
        """Initialize a MetamorphicTestCaseGenerator instance.

        Args:
            grammar (Grammar): The input grammar.
            semantic_constraints (ISLaFml, optional): The semantic constraints.
                Defaults to "true".
            metamorphic_relations (ISLaFml, optional): The metamorphic relations.
                Defaults to "true".
            config (GeneratorConfig, optional): The configuration for the generator.
            follow_ups_per_source (int, optional): The number of follow-up inputs
                to generate per source input. Defaults to 1.
            reuse_follow_ups (bool, optional): Whether to reuse follow-up inputs.
                Defaults to False.
            max_tries_inputgen (int, optional): The maximum number of tries to
                generate a valid test case. Defaults to 10.
            max_cache_size (int, optional): The maximum size of the cache for
                (source, follow-up) pairs. Defaults to 100.
            max_sources_size (int, optional): The maximum size of the cache for
                potential sources. Defaults to 100.
            use_cache_ratio (float, optional): The probability of using a cached
                (source, follow-up) pair instead of generating a new one.
                Defaults to 0.5.
            use_sources_ratio (float, optional): The probability of using a cached
                source input instead of generating a new one. Defaults to 0.5.
        """
        self._grammar = grammar
        self._semantic_constraints = semantic_constraints
        if config is None:
            self._config = GeneratorConfig()
        else:
            self._config = config
        super().__init__(
            self._grammar,
            self._semantic_constraints,
            self._config,
        )
        self._metamorphic_relations = metamorphic_relations
        self._max_tries_inputgen = max_tries_inputgen
        self._follow_ups_per_source = follow_ups_per_source
        self._reuse_follow_ups = reuse_follow_ups
        self._pair_semantic_constraints = create_pair_formula(
            self._semantic_constraints,
            build_pair_grammar(self._grammar),
        )
        self._combined_formula: ISLaFml = (
            f"({self._pair_semantic_constraints}) and ({self._metamorphic_relations})"
        )

        # TODO: Improve caching mechanism - TTL, size limit, etc.
        self._potential_sources: deque[str] = deque(maxlen=max_sources_size)
        self._cache: deque[tuple[str, str]] = deque(maxlen=max_cache_size)
        self._use_cache_ratio = use_cache_ratio
        self._use_sources_ratio = use_sources_ratio

        self.parser = self._init_parser()

    def generate_source(self) -> str:
        """Generate a source input.

        Returns:
            str: A valid source input for the system under test.
        """
        if self._potential_sources and random.random() < self._use_sources_ratio:
            source = self._potential_sources.popleft()
            self.log.debug("Using cached input as source: %s", source)
            return source
        return self.generate_input()

    def generate_follow_ups(self, source_input: str) -> ImmutableList[str]:
        """Generate follow-up inputs based on the source input.

        Args:
            source_input (str): The source input used for follow-up generation.

        Returns:
            ImmutableList[str]: A list of follow-up inputs for the system under test.
        """
        # Parse the source input to a derivation tree
        source_tree: DerivationTree = self.parser.parse(source_input)

        self.log.debug(
            "Constructing an open derivation tree with the source input.",
        )
        open_tree: DerivationTree = construct_open_tree(
            source_tree.children[0],
        )

        # Finish the open derivation tree using an ISLaSolver
        follow_up_generator = create_solver(
            grammar=build_pair_grammar(self._grammar),
            formula=self._combined_formula,
            configuration=self._config.solver_config,  # TODO: Consider using a different config here
            initial_tree=open_tree,
        )

        follow_ups: set[str] = set()
        while len(follow_ups) < self._follow_ups_per_source:
            try:
                solution = str(follow_up_generator.solve())
                _, _, follow_up = solution.partition(SEPARATOR)
                if not follow_up:
                    self.log.warning(
                        "Unexpected output from the solver: %s",
                        solution,
                    )
                    continue
                follow_ups.add(follow_up)
            except StopIteration:
                self.log.info(
                    "The follow-up generator stopped after producing %s inputs.",
                    len(follow_ups),
                )
                break

        if not follow_ups:
            self.log.warning(
                "No follow-ups generated for source: %s",
                source_input,
            )
            # raise RuntimeError(f"No follow-ups generated for source: {source_input}")

        return tuple(follow_ups)

    def generate_test_case(self) -> ImmutableList[str]:
        """Generate a (source, follow-up) test case."""
        # TODO: Consider adding multiple tries for the full test case generation
        if self._cache and random.random() < self._use_cache_ratio:
            source, follow = self._cache.popleft()
            self.log.debug("Using cached pair: %s -> %s", source, follow)
            if self._reuse_follow_ups:
                self._potential_sources.append(follow)
            return (source, follow)

        trials: int = 0
        while trials < self._max_tries_inputgen:
            trials += 1
            source = self.generate_source()
            follow_ups = self.generate_follow_ups(source)
            if follow_ups:
                break
        if not follow_ups:
            raise RuntimeError(
                f"Failed to generate follow-ups for '{source}' after {trials} trials.",
            )

        # Cache extra follow-ups
        for extra in follow_ups[1:]:
            self._cache.append((source, extra))

        follow = follow_ups[0]
        if self._reuse_follow_ups:
            self._potential_sources.append(follow)

        if source == follow:
            self.log.warning(
                "Source and follow-up are the same: %s -> %s",
                source,
                follow,
            )
            # TODO: What should we do if the source and follow-up are always the same?
            # We could add an ISLa formula to prevent this,
            # but it might cause the generator to hang

        self.log.info("Generated test case: %s -> %s", source, follow)
        return (source, follow)


def construct_open_tree(source_tree: DerivationTree) -> DerivationTree:
    """Create an open derivation tree from a source derivation tree.

    Args:
        source_tree (DerivationTree): The source derivation tree.

    Returns:
        DerivationTree: An open derivation tree for metamorphic testing.
    """
    return DerivationTree(
        "<start>",
        [
            DerivationTree(SOURCE_INPUT_NT, [source_tree]),
            DerivationTree(SEPARATOR, ()),
            DerivationTree(FOLLOWUP_INPUT_NT),
        ],
    )
