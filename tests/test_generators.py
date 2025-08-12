import string

from isla.helpers import is_valid_grammar

from amadeus.generators import (
    GrammarBasedTestCaseGenerator,
    MetamorphicTestCaseGenerator,
    SemanticTestCaseGenerator,
)


def test_base_test_case_generator() -> None:
    grammar = {
        "<start>": ["<A>"],
        "<A>": ["a", "b", "c"],
    }
    generator = GrammarBasedTestCaseGenerator(grammar)
    test_case = generator.generate_test_case()
    assert len(test_case) == 1
    assert isinstance(test_case[0], str)
    assert test_case[0] in ["a", "b", "c"]


def test_semantic_test_case_generator_without_semantic_constraints() -> None:
    grammar = {
        "<start>": ["<A>"],
        "<A>": ["a", "b", "c"],
    }
    generator = SemanticTestCaseGenerator(grammar)
    test_case = generator.generate_test_case()
    assert len(test_case) == 1
    assert isinstance(test_case[0], str)
    assert test_case[0] in ["a", "b", "c"]


def test_semantic_test_case_generator_with_semantic_constraint() -> None:
    grammar = {
        "<start>": ["<A>"],
        "<A>": ["a", "b", "c"],
    }
    fml = 'str.contains(<A>, "a")'
    generator = SemanticTestCaseGenerator(grammar, fml)
    test_case = generator.generate_test_case()
    assert len(test_case) == 1
    assert isinstance(test_case[0], str)
    assert test_case[0] == "a"


def test_metamorphic_test_case_generator_without_any_constraints() -> None:
    grammar = {
        "<start>": ["<A>"],
        "<A>": ["a", "b", "c"],
    }
    generator = MetamorphicTestCaseGenerator(grammar)
    test_case = generator.generate_test_case()
    assert len(test_case) == 2
    assert all(isinstance(tc, str) for tc in test_case)
    assert all(tc in ["a", "b", "c"] for tc in test_case)


def test_metamorphic_test_case_generator_with_semantic_constraint() -> None:
    grammar = {
        "<start>": ["<num>"],
        "<num>": [str(i) for i in range(10)],
    }
    sem_constr = "str.to.int(<num>) > 2"
    generator = MetamorphicTestCaseGenerator(grammar, sem_constr)
    test_case = generator.generate_test_case()
    assert len(test_case) == 2
    assert all(isinstance(tc, str) for tc in test_case)
    assert all(int(tc) > 2 for tc in test_case)


def test_metamorphic_test_case_generator_with_all_constraints() -> None:
    grammar = {
        "<start>": ["<num>"],
        "<num>": [str(i) for i in range(10)],
    }
    sem_constr = "str.to.int(<num>) > 2"
    metam_rel = "str.to.int(<_inpSource_>) < str.to.int(<_inpFollowUp_>)"
    generator = MetamorphicTestCaseGenerator(grammar, sem_constr, metam_rel)
    for _ in range(1):
        test_case = generator.generate_test_case()
        assert len(test_case) == 2
        assert int(test_case[0]) > 2
        assert int(test_case[1]) > 2
        assert int(test_case[0]) < int(test_case[1])


def test_metamorphic_xml() -> None:
    bill_grammar = {
        "<start>": ["<bill>"],
        "<bill>": ["<lt>bill<gt><items><total><lt>/bill<gt>"],
        "<items>": ["<item><item><item>"],
        "<item>": ['<lt>item id="<id>" price="<price>" /<gt>'],
        "<total>": ["<lt>total<gt><number><lt>/total<gt>"],
        "<id>": ["<string>"],
        "<price>": ["<number>"],
        "<string>": ["<chars>"],
        "<chars>": ["<char>", "<char><chars>"],
        "<char>": list(string.ascii_letters),
        "<number>": ["<digit><number>", "<digit>"],
        "<digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
        "<lt>": ["<"],
        "<gt>": [">"],
    }
    assert is_valid_grammar(bill_grammar)

    semantic_constraint = """
        str.to.int(<total>.<number>) = 
        str.to.int(<items>.<item>[1].<price>) + 
        str.to.int(<items>.<item>[2].<price>) + 
        str.to.int(<items>.<item>[3].<price>)
    """
    input_mr = """<_inpSource_>.<bill>.<total>.<number> = <_inpFollowUp_>.<bill>.<total>.<number>"""
    generator = MetamorphicTestCaseGenerator(
        bill_grammar, semantic_constraint, input_mr
    )
    for _ in range(10):
        test_case = generator.generate_test_case()
        assert len(test_case) == 2
