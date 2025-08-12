import re

from amadeus.constants import (
    FOLLOWUP_INPUT_NT,
    FOLLOWUP_OUTPUT_NT,
    IO_INPUT_NT,
    IO_OUTPUT_NT,
    SEPARATOR,
    SOURCE_INPUT_NT,
    SOURCE_OUTPUT_NT,
    START_NT,
)
from amadeus.typedefs import Grammar


def _check_overlaps(
    g1: Grammar,
    g2: Grammar,
    shared_nonterminals: set[str] | None = None,
) -> None:
    """Ensure two grammars do not conflict on non-shared nonterminals.

    Args:
        g1 (Grammar): The first grammar.
        g2 (Grammar): The second grammar.
        shared_nonterminals (set[str], optional): A set of nonterminals
            that are shared across the two grammars. Defaults to None.

    Raises:
        ValueError: If overlapping keys have different expansions.
    """
    shared = set(shared_nonterminals or [])
    shared.add(START_NT)

    overlapping = set(g1) & set(g2)
    overlapping -= shared
    if overlapping:
        for nt in overlapping:
            if g1[nt] != g2[nt]:
                raise ValueError(
                    f"Conflict for nonterminal '{nt}': {g1[nt]} != {g2[nt]}",
                )


def _combine_grammars(
    g1: Grammar,
    g2: Grammar,
    left_nt: str,
    right_nt: str,
    separator: str = SEPARATOR,
    shared_nonterminals: set[str] | None = None,
) -> Grammar:
    """Merge two grammars under a new start symbol.

    Internal helper to merge two grammars under a new start symbol that combines
    their start nonterminals with a separator.

    Args:
        g1 (Grammar): The first (left) grammar.
        g2 (Grammar): The second (right) grammar.
        left_nt (str): Nonterminal for the first grammar's start.
        right_nt (str): Nonterminal for the second grammar's start.
        separator (str): String to separate the combined nonterminals.
        shared_nonterminals (set[str], optional):
            Set of nonterminals allowed to overlap.

    Returns:
        Grammar: A new grammar combining g1 and g2.
    """
    _check_overlaps(g1, g2, shared_nonterminals)

    merged: Grammar = {**g1, **g2}

    # Define new start rule
    merged[START_NT] = [f"{left_nt}{separator}{right_nt}"]
    merged[left_nt] = g1[START_NT]
    merged[right_nt] = g2[START_NT]
    return merged


def build_pair_grammar(grammar: Grammar) -> Grammar:
    """Build a grammar for generating pairs of source and follow-up inputs.

    Args:
        grammar (Grammar): The original grammar to be transformed.

    Returns:
        Grammar: The transformed grammar.
    """
    return _combine_grammars(
        grammar,
        grammar,
        left_nt=SOURCE_INPUT_NT,
        right_nt=FOLLOWUP_INPUT_NT,
        shared_nonterminals={START_NT},
    )


def create_input_output_grammar(
    input_grammar: Grammar,
    output_grammar: Grammar,
    shared_nonterminals: set[str] | None = None,
) -> Grammar:
    """Create an input-output grammar from given input and output grammars.

    Args:
        input_grammar (Grammar): The input grammar.
        output_grammar (Grammar): The output grammar.
        shared_nonterminals (set[str], optional): A set of nonterminals
            that are shared across the two grammars. Defaults to None.

    Returns:
        Grammar: The input-output grammar.
    """
    return _combine_grammars(
        input_grammar,
        output_grammar,
        left_nt=IO_INPUT_NT,
        right_nt=IO_OUTPUT_NT,
        shared_nonterminals=shared_nonterminals,
    )


def create_output_output_grammar(grammar: Grammar) -> Grammar:
    """Create an output-output grammar from a single output grammar.

    Args:
        grammar (Grammar): The output grammar.

    Returns:
        Grammar: The output-output grammar.
    """
    return _combine_grammars(
        grammar,
        grammar,
        left_nt=SOURCE_OUTPUT_NT,
        right_nt=FOLLOWUP_OUTPUT_NT,
        shared_nonterminals={START_NT},
    )


def create_combined_grammar(
    ref_grammar: Grammar,
    test_grammar: Grammar,
    shared_nonterminals: set[str] | None = None,
) -> Grammar:
    """Create a combined grammar from two grammars.

    Args:
        ref_grammar (Grammar): The reference grammar.
        test_grammar (Grammar): The test grammar.
        shared_nonterminals (set[str], optional): A set of nonterminals
            that are shared across the two grammars. Defaults to None.

    Returns:
        Grammar: The combined grammar.
    """
    return _combine_grammars(
        ref_grammar,
        test_grammar,
        left_nt=SOURCE_OUTPUT_NT,
        right_nt=FOLLOWUP_OUTPUT_NT,
        shared_nonterminals=shared_nonterminals,
    )


def dict_to_bnf(grammar: dict[str, list[str]]) -> str:
    """Convert a dict-based grammar to a BNF-style string.

    Each production string is split into <nonterminal> segments and literal segments.
    Literal segments (including spaces) are wrapped in double quotes.

    Args:
        grammar: dict mapping nonterminals (e.g. '<A>') to lists of production strings.
                 Insertion order of this dict defines output order.

    Returns:
        A multiline BNF-like string where each line is
            <nonterminal> ::= production1 | production2 | ...
        with a trailing newline.
    """
    lines: list[str] = []
    for lhs, prods in grammar.items():
        formatted_prods: list[str] = []
        for prod in prods:
            # split around nonterminals, preserving them
            segments = re.split(r"(<[^>]+>)", prod)
            tokens: list[str] = []
            for seg in segments:
                if not seg:
                    continue
                if re.fullmatch(r"<[^>]+>", seg):
                    tokens.append(seg)
                else:
                    # literal (may include spaces)
                    tokens.append(f'"{seg}"')
            formatted_prods.append(" ".join(tokens))
        lines.append(f"{lhs} ::= {' | '.join(formatted_prods)}")
    return "\n".join(lines) + "\n"


def bnf_to_dict(bnf: str) -> dict[str, list[str]]:
    """Convert a BNF-style string back into a dict-based grammar.

    Recognizes in each production:
      - <Nonterminals> (e.g. <A>)
      - double-quoted literals (e.g. "foo bar")
      - single-quoted literals (e.g. 'x')

    Args:
        bnf: multiline string with lines like:
             <A> ::= <B> "x" | ' ' <C>

    Returns:
        dict mapping each LHS nonterminal to a list of production strings,
        where each production string concatenates tokens directly (including spaces).
    """
    grammar: dict[str, list[str]] = {}
    token_pattern = re.compile(r"(<[^>]+>)|(\"[^\"]*\")|('[^']*')")
    for line in bnf.splitlines():
        text = line.strip()
        if not text or text.startswith("#"):
            continue
        lhs, rhs = map(str.strip, text.split("::=", 1))
        alternatives = [alt.strip() for alt in rhs.split("|")]
        prods: list[str] = []
        for alt in alternatives:
            parts: list[str] = []
            for grp in token_pattern.findall(alt):
                tok: str = next(filter(None, grp))
                if tok.startswith("<"):
                    parts.append(tok)
                else:
                    # strip surrounding quotes
                    parts.append(tok[1:-1])
            prods.append("".join(parts))
        grammar[lhs] = prods
    return grammar
