# Config for running differential tests on the `yj` tool (JSON -> YAML/TOML)
# using the CLI of Amadeus.

from __future__ import annotations

import json

import yaml  # type: ignore
from isla.fuzzer import is_valid_grammar

from amadeus.runners import PipeRunner

SAFE_JSON_GRAMMAR = {
    "<start>": ["<json>"],
    "<json>": ["<object>"],
    "<ws>": ["", " "],
    "<object>": ["{<ws><members><ws>}"],
    "<members>": ["<member>", "<member>,<ws><members>"],
    "<member>": ["<ws><nonempty_string><ws>:<ws><value><ws>"],
    "<value>": ["<object>", "<array>", "<string>", "<integer>", "<boolean>"],
    "<boolean>": ["true", "false"],
    "<array>": ["<string_array>", "<integer_array>", "<object_array>"],
    "<string_array>": ["[<ws><string_elements><ws>]"],
    "<integer_array>": ["[<ws><integer_elements><ws>]"],
    "<object_array>": ["[<ws><object_elements><ws>]"],
    "<string_elements>": ["<string>", "<string>,<ws><string_elements>"],
    "<integer_elements>": ["<integer>", "<integer>,<ws><integer_elements>"],
    "<object_elements>": ["<object>", "<object>,<ws><object_elements>"],
    "<string>": ['"<characters>"', '""'],
    "<nonempty_string>": ['"<characters>"'],
    "<characters>": ["<start_char>", "<characters><character>"],
    "<start_char>": [*list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")],
    "<character>": [
        *list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_:")
    ],
    "<integer>": ["<digit>", "<onenine><digits>", "-<digit>", "-<onenine><digits>"],
    "<digits>": ["<digit>", "<digit><digits>"],
    "<digit>": [*"0123456789"],
    "<onenine>": [*"123456789"],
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
        *list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
    ],
    "<yaml-key_char>": [
        *list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_.")
    ],
    "<yaml-string_char>": [
        *list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_:.")
    ],
    "<yaml-integer>": [
        "<yaml-digit>",
        "<yaml-onenine><yaml-digits>",
        "-<yaml-digit>",
        "-<yaml-onenine><yaml-digits>",
    ],
    "<yaml-digits>": ["<yaml-digit>", "<yaml-digit><yaml-digits>"],
    "<yaml-digit>": [*"0123456789"],
    "<yaml-onenine>": [*"123456789"],
    "<yaml-boolean>": ["true", "false"],
    "<yaml-ws>": ["", " ", "\t"],
}

# Final (prefixed) TOML grammar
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
        *list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
    ],
    "<toml-character>": [
        *list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_:.")
    ],
    "<toml-integer>": [
        "<toml-digit>",
        "<toml-onenine><toml-digits>",
        "-<toml-digit>",
        "-<toml-onenine><toml-digits>",
    ],
    "<toml-digits>": ["<toml-digit>", "<toml-digit><toml-digits>"],
    "<toml-digit>": [*"0123456789"],
    "<toml-onenine>": [*"123456789"],
    "<toml-key>": ["<toml-simple_key>", "<toml-simple_key>.<toml-key>"],
    "<toml-simple_key>": ["<toml-bare_key>", "<toml-quoted_key>"],
    "<toml-bare_key>": ["<toml-bare_key_str>"],
    "<toml-bare_key_str>": ["<toml-start_char>", "<toml-bare_key><toml-key_char>"],
    "<toml-quoted_key>": ['"<toml-key_name>"'],
    "<toml-key_name>": ["<toml-characters>"],
    "<toml-key_char>": [
        *list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_")
    ],
    "<toml-ws>": ["", " ", "\t"],
}

assert is_valid_grammar(SAFE_JSON_GRAMMAR)
assert is_valid_grammar(SAFE_YAML_FLOW_GRAMMAR)
assert is_valid_grammar(SAFE_TOML_GRAMMAR)


targets = [
    PipeRunner("yj -jy"),  # JSON -> YAML
    PipeRunner("yj -jt"),  # JSON -> TOML
]
input_grammar = SAFE_JSON_GRAMMAR
reference_grammar = SAFE_YAML_FLOW_GRAMMAR
target_grammar = SAFE_TOML_GRAMMAR

equivalence_relation = """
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


def input_processor(inp: str) -> str:
    """Ensure generated input is valid JSON before sending to runners."""
    try:
        parsed = json.loads(inp)
        return json.dumps(parsed)
    except json.JSONDecodeError:
        return ""


def output_processor(yaml_str: str | None) -> str | None:
    """Flatten YAML to a canonical one-line flow style string when parseable."""

    def _is_valid_yaml(s: str) -> bool:
        try:
            res = yaml.safe_load(s)
            return isinstance(res, (dict, list))
        except yaml.YAMLError:
            return False

    if yaml_str is None:
        return None

    if not _is_valid_yaml(yaml_str):
        return yaml_str

    data = yaml.safe_load(yaml_str)
    flattened = yaml.dump(data, default_flow_style=True).rstrip("\n").replace("\n", "")
    while "  " in flattened:
        flattened = flattened.replace("  ", " ")
    return str(flattened)
