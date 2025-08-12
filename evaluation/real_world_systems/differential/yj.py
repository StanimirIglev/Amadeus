import json
from pathlib import Path

import yaml  # type: ignore
from isla.fuzzer import is_valid_grammar
from isla.solver import ISLaSolver

from amadeus.builder import TestBotBuilder
from amadeus.evaluators.evaluator import CrossOutputEvaluator
from amadeus.generators import GrammarBasedTestCaseGenerator
from amadeus.managers import DifferentialTestManager
from amadeus.results import (
    AggregateResultsObserver,
    ConsoleResultsObserver,
    FileResultsObserver,
)
from amadeus.runners import PipeRunner

SAFE_JSON_GRAMMAR = {
    "<start>": ["<json>"],
    # JSON must start with an object (for TOML)
    "<json>": ["<object>"],
    "<ws>": ["", " "],
    # JSON object: requires at least one member (for TOML)
    "<object>": ["{<ws><members><ws>}"],
    "<members>": ["<member>", "<member>,<ws><members>"],
    "<member>": ["<ws><nonempty_string><ws>:<ws><value><ws>"],
    # Allowed value types (TOML + YAML-safe)
    "<value>": [
        "<object>",
        "<array>",
        "<string>",
        "<integer>",
        "<boolean>",
    ],
    "<boolean>": ["true", "false"],
    # Homogeneous arrays only
    "<array>": [
        "<string_array>",
        "<integer_array>",
        "<object_array>",
    ],
    "<string_array>": ["[<ws><string_elements><ws>]"],
    "<integer_array>": ["[<ws><integer_elements><ws>]"],
    "<object_array>": ["[<ws><object_elements><ws>]"],
    # Elements in arrays (Note: TOML does not allow empty arrays)
    "<string_elements>": ["<string>", "<string>,<ws><string_elements>"],
    "<integer_elements>": ["<integer>", "<integer>,<ws><integer_elements>"],
    "<object_elements>": ["<object>", "<object>,<ws><object_elements>"],
    # String keys/values
    "<string>": ['"<characters>"', '""'],
    "<nonempty_string>": ['"<characters>"'],
    "<characters>": ["<start_char>", "<characters><character>"],
    "<start_char>": [*list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")],
    "<character>": [
        *list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_:"),
    ],  # Safe characters only
    # Integer
    "<integer>": [
        "<digit>",
        "<onenine><digits>",
        "-<digit>",
        "-<onenine><digits>",
    ],
    "<digits>": ["<digit>", "<digit><digits>"],
    "<digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
    "<onenine>": ["1", "2", "3", "4", "5", "6", "7", "8", "9"],
}

SAFE_YAML_FLOW_GRAMMAR = {
    "<start>": ["<yaml>"],
    "<yaml>": ["<mapping>"],
    "<mapping>": ["{<ws><pairs><ws>}"],
    "<pairs>": ["<pair>", "<pair>,<ws><pairs>"],
    "<pair>": ["<ws><key><ws>:<ws><value><ws>"],
    "<key>": ["<bare_key>", "<quoted_key>"],
    "<bare_key>": ["<start_char>", "<bare_key><key_char>"],
    "<quoted_key>": ['"<characters>"', "'<characters>'"],
    "<value>": ["<mapping>", "<sequence>", "<string>", "<integer>", "<boolean>"],
    "<sequence>": ["[<ws><elements><ws>]"],
    "<elements>": ["<value>", "<value>,<ws><elements>"],
    # String handling (quoted or bare)
    "<string>": ['"<characters>"', "<bare_string>", "''", '""', "'<characters>'"],
    "<bare_string>": ["<start_char>", "<bare_string><string_char>"],
    "<characters>": ["<start_char>", "<characters><string_char>"],
    "<start_char>": [*list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")],
    "<key_char>": [
        *list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_"),
    ],
    "<string_char>": [
        *list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_:"),
    ],
    "<integer>": ["<digit>", "<onenine><digits>", "-<digit>", "-<onenine><digits>"],
    "<digits>": ["<digit>", "<digit><digits>"],
    "<digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
    "<onenine>": ["1", "2", "3", "4", "5", "6", "7", "8", "9"],
    "<boolean>": ["true", "false"],
    "<ws>": ["", " ", "\t"],
}

SAFE_YAML_FLOW_GRAMMAR = {
    "<start>": ["<yaml-yaml>"],
    "<yaml-yaml>": ["<yaml-mapping>"],
    "<yaml-mapping>": ["{<yaml-ws><yaml-pairs><yaml-ws>}"],
    "<yaml-pairs>": ["<yaml-pair>", "<yaml-pair>,<yaml-ws><yaml-pairs>"],
    "<yaml-pair>": ["<yaml-ws><yaml-key><yaml-ws>:<yaml-ws><yaml-value><yaml-ws>"],
    "<yaml-key>": ["<yaml-bare_key>", "<yaml-quoted_key>"],
    "<yaml-bare_key>": ["<yaml-bare_key_str>"],
    "<yaml-bare_key_str>": ["<yaml-start_char>", "<yaml-bare_key><yaml-key_char>"],
    "<yaml-quoted_key>": ['"<yaml-key_name>"', "'<yaml-key_name>'"],
    "<yaml-key_name>": ["<yaml-characters>"],
    "<yaml-value>": [
        "<yaml-mapping>",
        "<yaml-sequence>",
        "<yaml-string>",
        "<yaml-integer>",
        "<yaml-boolean>",
    ],
    "<yaml-sequence>": ["[<yaml-ws><yaml-elements><yaml-ws>]"],
    "<yaml-elements>": ["<yaml-value>", "<yaml-value>,<yaml-ws><yaml-elements>"],
    "<yaml-string>": [
        '"<yaml-characters>"',
        "<yaml-bare_string>",
        "''",
        '""',
        "'<yaml-characters>'",
    ],
    "<yaml-bare_string>": ["<yaml-start_char>", "<yaml-bare_string><yaml-string_char>"],
    "<yaml-characters>": ["<yaml-start_char>", "<yaml-characters><yaml-string_char>"],
    "<yaml-start_char>": [
        *list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"),
    ],
    "<yaml-key_char>": [
        *list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_."),
    ],
    "<yaml-string_char>": [
        *list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_:."),
    ],
    "<yaml-integer>": [
        "<yaml-digit>",
        "<yaml-onenine><yaml-digits>",
        "-<yaml-digit>",
        "-<yaml-onenine><yaml-digits>",
    ],
    "<yaml-digits>": ["<yaml-digit>", "<yaml-digit><yaml-digits>"],
    "<yaml-digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
    "<yaml-onenine>": ["1", "2", "3", "4", "5", "6", "7", "8", "9"],
    "<yaml-boolean>": ["true", "false"],
    "<yaml-ws>": ["", " ", "\t"],
}

SAFE_TOML_GRAMMAR = {
    "<start>": ["<toml>"],
    "<toml>": ["<statements><opt_newlines>"],
    "<statements>": [
        "<statement>",
        "<statement><newlines><statements>",
    ],
    "<opt_newlines>": ["", "<newlines>"],
    "<newlines>": ["<newline>", "<newline><newlines>"],
    "<newline>": ["\n"],
    "<statement>": ["<keyval>", "<table>"],
    "<keyval>": ["<ws><key><ws>=<ws><value><ws>"],
    "<table>": [
        "<ws>[<ws><key><ws>]<ws>",
        "<ws>[[<ws><key><ws>]]<ws>",
    ],
    # Allowed value types (same as JSON grammar)
    "<value>": ["<string>", "<integer>", "<boolean>", "<array>"],
    "<boolean>": ["true", "false"],
    "<array>": [
        "<string_array>",
        "<integer_array>",
    ],
    "<string_array>": ["[<ws><string_elements><ws>]"],
    "<integer_array>": ["[<ws><integer_elements><ws>]"],
    "<string_elements>": ["<string>", "<string>,<ws><string_elements>"],
    "<integer_elements>": ["<integer>", "<integer>,<ws><integer_elements>"],
    # Strings — TOML uses quoted strings
    "<string>": ['"<characters>"', '""'],  # Empty string is allowed
    "<characters>": ["<start_char>", "<characters><character>"],
    "<start_char>": [*list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")],
    "<character>": [
        *list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_:"),
    ],
    # Integer — same as JSON grammar
    "<integer>": ["<digit>", "<onenine><digits>", "-<digit>", "-<onenine><digits>"],
    "<digits>": ["<digit>", "<digit><digits>"],
    "<digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
    "<onenine>": ["1", "2", "3", "4", "5", "6", "7", "8", "9"],
    "<key>": ["<simple_key>", "<simple_key>.<key>"],  # dotted keys
    "<simple_key>": ["<bare_key>", "<quoted_key>"],
    "<bare_key>": ["<start_char>", "<bare_key><key_char>"],
    "<quoted_key>": ['"<characters>"'],
    "<key_char>": [
        *list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_"),
    ],
    # Whitespace
    "<ws>": ["", " ", "\t"],
}

SAFE_TOML_GRAMMAR = {
    "<start>": ["<toml-toml>"],
    "<toml-toml>": ["<toml-statements><toml-opt_newlines>"],
    "<toml-statements>": [
        "<toml-statement>",
        "<toml-statement><toml-newlines><toml-statements>",
    ],
    "<toml-opt_newlines>": ["", "<toml-newlines>"],
    "<toml-newlines>": ["<toml-newline>", "<toml-newline><toml-newlines>"],
    "<toml-newline>": ["\n"],
    "<toml-statement>": ["<toml-keyval>", "<toml-table>"],
    "<toml-keyval>": ["<toml-ws><toml-key><toml-ws>=<toml-ws><toml-value><toml-ws>"],
    "<toml-table>": [
        "<toml-ws>[<toml-ws><toml-key><toml-ws>]<toml-ws>",
        "<toml-ws>[[<toml-ws><toml-key><toml-ws>]]<toml-ws>",
    ],
    "<toml-value>": [
        "<toml-string>",
        "<toml-integer>",
        "<toml-boolean>",
        "<toml-array>",
    ],
    "<toml-boolean>": ["true", "false"],
    "<toml-array>": ["<toml-string_array>", "<toml-integer_array>"],
    "<toml-string_array>": ["[<toml-ws><toml-string_elements><toml-ws>]"],
    "<toml-integer_array>": ["[<toml-ws><toml-integer_elements><toml-ws>]"],
    "<toml-string_elements>": [
        "<toml-string>",
        "<toml-string>,<toml-ws><toml-string_elements>",
    ],
    "<toml-integer_elements>": [
        "<toml-integer>",
        "<toml-integer>,<toml-ws><toml-integer_elements>",
    ],
    "<toml-string>": ['"<toml-characters>"', '""'],
    "<toml-characters>": ["<toml-start_char>", "<toml-characters><toml-character>"],
    "<toml-start_char>": [
        *list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"),
    ],
    "<toml-character>": [
        *list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_:."),
    ],
    "<toml-integer>": [
        "<toml-digit>",
        "<toml-onenine><toml-digits>",
        "-<toml-digit>",
        "-<toml-onenine><toml-digits>",
    ],
    "<toml-digits>": ["<toml-digit>", "<toml-digit><toml-digits>"],
    "<toml-digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
    "<toml-onenine>": ["1", "2", "3", "4", "5", "6", "7", "8", "9"],
    "<toml-key>": ["<toml-simple_key>", "<toml-simple_key>.<toml-key>"],
    "<toml-simple_key>": ["<toml-bare_key>", "<toml-quoted_key>"],
    "<toml-bare_key>": ["<toml-bare_key_str>"],
    "<toml-bare_key_str>": ["<toml-start_char>", "<toml-bare_key><toml-key_char>"],
    "<toml-quoted_key>": ['"<toml-key_name>"'],
    "<toml-key_name>": ["<toml-characters>"],
    "<toml-key_char>": [
        *list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_"),
    ],
    "<toml-ws>": ["", " ", "\t"],
}


assert is_valid_grammar(SAFE_JSON_GRAMMAR), "Safe JSON grammar is not valid"
assert is_valid_grammar(SAFE_YAML_FLOW_GRAMMAR), "YAML flow grammar is not valid"
assert is_valid_grammar(SAFE_TOML_GRAMMAR), "TOML grammar is not valid"


j2y_runner = PipeRunner("yj -jy")
j2t_runner = PipeRunner("yj -jt")


fuzzer = GrammarBasedTestCaseGenerator(SAFE_JSON_GRAMMAR)

# yaml_parser = ISLaSolver(grammar=SAFE_YAML_FLOW_GRAMMAR)
# toml_parser = ISLaSolver(grammar=SAFE_TOML_GRAMMAR)

manager = DifferentialTestManager(runners=[j2y_runner, j2t_runner])

relation = """
(
    forall <yaml-bare_key> ybk1 in <_outSource_>: (
        (exists <toml-bare_key> tbk1 in <_outFollowUp_>: (ybk1 = tbk1))
        or
        (exists <toml-quoted_key> tqk1 in <_outFollowUp_>: (ybk1 = tqk1.<toml-key_name>))
    )
)
and
(
    forall <yaml-quoted_key> yqk2 in <_outSource_>: (
        (exists <toml-quoted_key> tqk2 in <_outFollowUp_>: (yqk2.<yaml-key_name> = tqk2.<toml-key_name>))
        or
        (exists <toml-bare_key> tbk2 in <_outFollowUp_>: (yqk2.<yaml-key_name> = tbk2))
    )
)
and
(
    forall <toml-bare_key> tbk3 in <_outFollowUp_>: (
        (exists <yaml-bare_key> ybk3 in <_outSource_>: (tbk3 = ybk3))
        or
        (exists <yaml-quoted_key> yqk3 in <_outSource_>: (tbk3 = yqk3.<yaml-key_name>))
    )
)
and
(
    forall <toml-quoted_key> tqk4 in <_outFollowUp_>: (
        (exists <yaml-quoted_key> yqk4 in <_outSource_>: (tqk4.<toml-key_name> = yqk4.<yaml-key_name>))
        or
        (exists <yaml-bare_key> ybk4 in <_outSource_>: (tqk4.<toml-key_name> = ybk4))
    )
)

"""

evaluator = CrossOutputEvaluator(
    ref_grammar=SAFE_YAML_FLOW_GRAMMAR,
    target_grammar=SAFE_TOML_GRAMMAR,
    cross_output_relations=relation,
    timeout=10,
)


def preprocess(inp: str) -> str:
    # Pre-process the input to ensure it's a valid JSON string
    try:
        parsed_inp = json.loads(inp)  # Validate JSON
        return json.dumps(parsed_inp)  # Ensure it's a valid JSON string
    except json.JSONDecodeError:
        print(f"Invalid JSON generated: {inp}")
        return '{"key": "value"}'  # Return an empty string for invalid JSON


def process_yaml(yaml_str: str | None) -> str | None:
    def is_valid_yaml(yaml_str: str) -> bool:
        try:
            res = yaml.safe_load(yaml_str)
            return isinstance(res, (dict, list))  # Ensure it's a valid YAML structure
        except yaml.YAMLError:
            return False

    if yaml_str is None:
        return None

    if not is_valid_yaml(yaml_str):
        return yaml_str  # Return original if not valid YAML
    data = yaml.safe_load(yaml_str)
    flattened_data = (
        yaml.dump(
            data,
            default_flow_style=True,
        )
        .rstrip("\n")
        .replace("\n", "")
    )
    while "  " in flattened_data:
        flattened_data = flattened_data.replace("  ", " ")
    return str(flattened_data)  # Return the flattened YAML string


builder = (
    TestBotBuilder()
    .set_test_case_generator(fuzzer)
    .set_input_processor(preprocess)
    .set_test_manager(manager)
    .set_output_processor(process_yaml)
    .set_evaluator(evaluator)
    .set_result_observer(FileResultsObserver(Path("results/")))
    .set_result_observer(AggregateResultsObserver())
    .set_result_observer(ConsoleResultsObserver())
)

if __name__ == "__main__":
    test_bot = builder.build()
    test_bot.run(minutes=30)
