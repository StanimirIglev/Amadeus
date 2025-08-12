from typing import Any

from grammar_graph.gg import GrammarGraph
from isla import language
from isla.derivation_tree import DerivationTree
from isla.parser import EarleyParser

ARRAY_GRAMMAR = {
    "<start>": ["<array>"],
    "<array>": ["[<integer-list>]"],
    "<integer-list>": ["<integer>", "<integer>, <integer-list>"],
    "<integer>": ["<digits>"],
    "<digits>": ["<digit>", "<non-zero-digit><digits>"],
    "<non-zero-digit>": ["1", "2", "3", "4", "5", "6", "7", "8", "9"],
    "<digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
}


def sort_constraint(
    graph: GrammarGraph | None,
    array_tree: DerivationTree,
    *args: Any,
    negate: bool = False,
) -> language.SemPredEvalResult:
    if not array_tree.is_complete():
        return language.SemPredEvalResult(None)
    sorted_string = str(sorted(eval(array_tree.to_string())))
    string_parser = EarleyParser(ARRAY_GRAMMAR)
    tree = string_parser.parse(sorted_string)
    trees = list(tree)
    assert len(trees) == 1
    tree = trees[0][1][0]
    sorted_tree = DerivationTree.from_parse_tree(tree)
    return language.SemPredEvalResult({array_tree: sorted_tree})


SORT_PREDICATE = language.SemanticPredicate(
    "amd.sort",
    1,
    sort_constraint,
    binds_tree=False,
    order=100,
)


def sorted_constraint(
    graph: GrammarGraph | None,
    array_tree: DerivationTree,
    *args: Any,
    negate: bool = False,
) -> language.SemPredEvalResult:
    if not array_tree.is_complete():
        return language.SemPredEvalResult(None)

    array = eval(array_tree.to_string())
    sorted_array = sorted(array)
    return language.SemPredEvalResult(array == sorted_array)


SORTED_PREDICATE = language.SemanticPredicate(
    "amd.sorted",
    1,
    sorted_constraint,
    binds_tree=False,
    order=100,
)


def replace_nonterminal_once(
    dtree: DerivationTree,
    items: list[DerivationTree],
    nonterminal: str,
) -> DerivationTree:
    """Replace trees in dtree with items.

    Replace each occurrence of nonterminal in dtree with the next
    tree from items, in order. Consumes items as it goes.

    :param dtree:         A tuple (symbol, children) representing a derivation tree.
    :param items:         A list of derivation trees to use as replacements.
    :param nonterminal:   The string symbol of the nonterminal to replace.
    :return:              A new tree with replacements.
    """
    symbol = dtree.value
    children = dtree.children
    if not children:
        return dtree
    if symbol == nonterminal and items:
        return items.pop(0)
    new_children = [
        replace_nonterminal_once(child, items, nonterminal) for child in children
    ]
    return DerivationTree(symbol, tuple(new_children))


def permute_constraint(
    graph: GrammarGraph | None,
    target_tree: DerivationTree,
    items_tree: DerivationTree,
    item: str,
    *args: Any,
    negate: bool = False,
) -> language.SemPredEvalResult:
    import random

    if not items_tree.is_complete():
        return language.SemPredEvalResult(None)
    children = items_tree.filter(lambda x: x.value == item)
    items = [child[1] for child in children]
    random.shuffle(items)
    permuted_tree = replace_nonterminal_once(items_tree, items, item)
    return language.SemPredEvalResult({target_tree: permuted_tree})


PERMUTE_PREDICATE = language.SemanticPredicate(
    "amd.permute",
    3,
    permute_constraint,
    binds_tree=False,
    order=100,
)
