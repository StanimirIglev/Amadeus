import pytest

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
from amadeus.utils.grammar_utils import (
    _check_overlaps,
    _combine_grammars,
    bnf_to_dict,
    build_pair_grammar,
    create_combined_grammar,
    create_input_output_grammar,
    create_output_output_grammar,
    dict_to_bnf,
)


def test_check_overlaps_no_overlap() -> None:
    """Non-overlapping grammars => no error."""
    g1 = {"<X>": ["x"]}
    g2 = {"<Y>": ["y"]}
    _check_overlaps(g1, g2)


def test_check_overlaps_same_expansion_silent() -> None:
    """Overlapping on <X> but same expansions => no error."""
    g1 = {"<X>": ["x"]}
    g2 = {"<X>": ["x"]}
    _check_overlaps(g1, g2)


def test_check_overlaps_different_expansion_raises() -> None:
    """Overlapping on <X> with different expansions => error."""
    g1 = {"<X>": ["x"]}
    g2 = {"<X>": ["y"]}
    with pytest.raises(ValueError) as excinfo:
        _check_overlaps(g1, g2)
    assert "Conflict for nonterminal '<X>': ['x'] != ['y']" in str(excinfo.value)


def test_check_overlaps_startnt_always_shared() -> None:
    """<start> is always shared, so no error even if it overlaps."""
    g1 = {START_NT: ["left"]}
    g2 = {START_NT: ["right"]}
    _check_overlaps(g1, g2)


def test_combine_grammars_basic_merge() -> None:
    """Grammars with no overlap should be merged under a new start."""
    g1 = {START_NT: ["<X>"], "<X>": ["x"]}
    g2 = {START_NT: ["<Y>"], "<Y>": ["y"]}
    merged = _combine_grammars(g1, g2, left_nt="<LNT>", right_nt="<RNT>")

    assert merged["<X>"] == ["x"]
    assert merged["<Y>"] == ["y"]
    assert merged[START_NT] == [f"<LNT>{SEPARATOR}<RNT>"]
    assert merged["<LNT>"] == ["<X>"]
    assert merged["<RNT>"] == ["<Y>"]


def test_combine_grammars_custom_separator() -> None:
    """Grammars should be merged with the given separator."""
    g1 = {START_NT: ["x"]}
    g2 = {START_NT: ["y"]}
    merged = _combine_grammars(g1, g2, left_nt="<L>", right_nt="<R>", separator=" * ")
    assert merged[START_NT] == ["<L> * <R>"]


def test_combine_grammars_conflict_raises() -> None:
    """Grammars with overlapping nonterminals should raise an error."""
    g1 = {START_NT: ["<X>"], "<X>": ["x1"]}
    g2 = {START_NT: ["<X>"], "<X>": ["x2"]}
    with pytest.raises(ValueError):
        _combine_grammars(g1, g2, left_nt="<L>", right_nt="<R>")


def test_build_pair_grammar_structure() -> None:
    """Test the structure of the pair grammar."""
    base = {START_NT: ["end"]}
    pair = build_pair_grammar(base)

    assert pair[START_NT] == [f"{SOURCE_INPUT_NT}{SEPARATOR}{FOLLOWUP_INPUT_NT}"]
    assert pair[SOURCE_INPUT_NT] == ["end"]
    assert pair[FOLLOWUP_INPUT_NT] == ["end"]


def test_create_input_output_grammar_structure() -> None:
    """Test the structure of the input-output grammar."""
    inp = {START_NT: ["input"]}
    out = {START_NT: ["output"]}
    io = create_input_output_grammar(inp, out)

    assert io[START_NT] == [f"{IO_INPUT_NT}{SEPARATOR}{IO_OUTPUT_NT}"]
    assert io[IO_INPUT_NT] == ["input"]
    assert io[IO_OUTPUT_NT] == ["output"]


def test_create_output_output_grammar_structure() -> None:
    """Test the structure of the output-output grammar."""
    base = {START_NT: ["output"]}
    oo = create_output_output_grammar(base)

    assert oo[START_NT] == [f"{SOURCE_OUTPUT_NT}{SEPARATOR}{FOLLOWUP_OUTPUT_NT}"]
    assert oo[SOURCE_OUTPUT_NT] == ["output"]
    assert oo[FOLLOWUP_OUTPUT_NT] == ["output"]


def test_create_combined_grammar_structure() -> None:
    """Test the structure of the combined grammar."""
    ref = {START_NT: ["R"]}
    test = {START_NT: ["T"]}
    comb = create_combined_grammar(ref, test)

    assert comb[START_NT] == [f"{SOURCE_OUTPUT_NT}{SEPARATOR}{FOLLOWUP_OUTPUT_NT}"]
    assert comb[SOURCE_OUTPUT_NT] == ["R"]
    assert comb[FOLLOWUP_OUTPUT_NT] == ["T"]


# Sample grammar for testing
_dict_grammar = {
    "<start>": ["<triangle>"],
    "<triangle>": ["<a> <b> <c>"],
    "<a>": ["<int>"],
    "<b>": ["<int>"],
    "<c>": ["<int>"],
    "<int>": ["<digit>", "<digit> <int>"],
    "<digit>": [str(d) for d in range(10)],
}

# Expected BNF representation
_bnf_grammar = (
    "<start> ::= <triangle>\n"
    '<triangle> ::= <a> " " <b> " " <c>\n'
    "<a> ::= <int>\n"
    "<b> ::= <int>\n"
    "<c> ::= <int>\n"
    '<int> ::= <digit> | <digit> " " <int>\n'
    "<digit> ::= " + " | ".join(f'"{d}"' for d in range(10)) + "\n"
)


def test_dict_to_bnf_roundtrip_and_exact() -> None:
    """Test round-trip conversion from dict to BNF and back."""
    bnf = dict_to_bnf(_dict_grammar)
    assert bnf == _bnf_grammar
    d = bnf_to_dict(bnf)
    assert d == _dict_grammar


def test_bnf_to_dict_roundtrip_and_exact() -> None:
    """Test round-trip conversion from BNF to dict and back."""
    d = bnf_to_dict(_bnf_grammar)
    assert d == _dict_grammar
    bnf = dict_to_bnf(d)
    assert bnf == _bnf_grammar


def test_dict_to_bnf_multiple_literals() -> None:
    """Test dict to BNF with multiple literals in a single rule."""
    custom = {"<X>": ["a b", "<Y>c"]}
    bnf = dict_to_bnf(custom)
    assert bnf == '<X> ::= "a b" | <Y> "c"\n'
    d = bnf_to_dict(bnf)
    assert d == custom


def test_empty_and_comments() -> None:
    """Test handling of empty rules and comments in BNF."""
    bnf = """
# comment line
<A> ::= "foo" | 'x'

<B> ::= <A>
"""
    d = bnf_to_dict(bnf)
    assert list(d.keys()) == ["<A>", "<B>"]
    assert d["<A>"] == ["foo", "x"]
    assert d["<B>"] == ["<A>"]
