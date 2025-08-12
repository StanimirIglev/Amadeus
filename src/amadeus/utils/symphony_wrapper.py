from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

from isla.derivation_tree import DerivationTree
from syntax_symphony.derivation_tree import DT
from syntax_symphony.fuzzer import SyntaxSymphony
from syntax_symphony.grammar import Grammar as SyntaxSymphonyGrammar


class SSWrapper(SyntaxSymphony):  # type: ignore
    """A wrapper around SyntaxSymphony to provide interface for the ISLa solver."""

    def __init__(
        self,
        grammar: "Grammar",  # type: ignore  # noqa: F821
        kcov: int = 2,
        min_depth: int = 1,
        max_depth: int = 10,
    ) -> None:
        """Initialize the SSWrapper with the given grammar and parameters."""
        super().__init__(
            SyntaxSymphonyGrammar(grammar),
            kcov=kcov,
            min_depth=min_depth,
            max_depth=max_depth,
        )

    # TODO: DRY!

    def isla_to_ss(self, tree: DerivationTree) -> DT:
        """Convert an ISLa DerivationTree to a SyntaxSymphony DT."""
        memo: dict[int, DT] = {}
        stack: list[tuple[DerivationTree, bool]] = [(tree, False)]

        while stack:
            node, visited = stack.pop()
            if not visited:
                stack.append((node, True))
                if node.children is not None:
                    stack.extend((ch, False) for ch in node.children)
            else:
                if node.children is None:
                    new_children: list[DT] | None = None
                elif node.children == ():
                    new_children = []
                else:
                    new_children = [memo[id(ch)] for ch in node.children]

                memo[id(node)] = DT(node.value, new_children)

        return memo[id(tree)]

    def ss_to_isla(self, tree: DT) -> DerivationTree:
        """Convert a SyntaxSymphony DT into an ISLa DerivationTree."""
        memo: dict[int, DerivationTree] = {}
        stack: list[tuple[DT, bool]] = [(tree, False)]

        while stack:
            node, visited = stack.pop()
            if not visited:
                stack.append((node, True))
                if node.children:
                    stack.extend((ch, False) for ch in node.children)

            else:
                if node.children is None:
                    new_children: Sequence[DerivationTree] | None = None
                elif node.children == []:
                    new_children = ()
                else:
                    new_children = [memo[id(ch)] for ch in node.children]

                memo[id(node)] = DerivationTree(node.symbol, new_children)

        return memo[id(tree)]

    def expand_tree(self, tree: DerivationTree) -> DerivationTree:
        """Expand the given DerivationTree using the SyntaxSymphony fuzzer."""
        return self.ss_to_isla(self.tree_fuzz(self.isla_to_ss(tree)))

    def fuzz_tree(self) -> DerivationTree:
        """Generate a fuzzed tree from the grammar."""
        return self.ss_to_isla(self.tree_fuzz())
