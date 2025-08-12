from copy import deepcopy

from isla.isla_predicates import STANDARD_STRUCTURAL_PREDICATES
from isla.language import (
    BoundVariable,
    ConjunctiveFormula,
    Constant,
    ExistsFormula,
    ForallFormula,
    Formula,
    NoopFormulaTransformer,
    parse_isla,
    unparse_isla,
)

from amadeus.constants import FOLLOWUP_INPUT_NT, SOURCE_INPUT_NT, START_NT
from amadeus.typedefs import SEMANTIC_PREDICATES, Grammar

START_CONST = START_NT[1:-1]
SOURCE_INPUT_CONST = SOURCE_INPUT_NT[1:-1]
FOLLOWUP_INPUT_CONST = FOLLOWUP_INPUT_NT[1:-1]


class MetamorphicTransformer(NoopFormulaTransformer):  # type: ignore
    def __init__(self, var: str):
        super().__init__()
        self.var = var  # either _inpSource_ or _inpFollowUp_
        self.bound_variable = BoundVariable(var, f"<{var}>")
        self.start_const = Constant(START_CONST, START_NT)

    def transform_forall_formula(self, formula: ForallFormula) -> Formula:
        formula.in_variable = self.bound_variable
        return formula

    def transform_exists_formula(self, formula: ExistsFormula) -> Formula:
        formula.in_variable = self.bound_variable
        return formula


def _wrap_isla_formula(fml: Formula, var: str) -> Formula:
    transformed_formula = deepcopy(fml)
    inp_src_var = BoundVariable(var, f"<{var}>")
    transformed_formula.in_variable = inp_src_var
    return ForallFormula(
        bound_variable=inp_src_var,
        in_variable=Constant(START_CONST, START_NT),
        inner_formula=transformed_formula,
        already_matched=transformed_formula.already_matched,
    )


def create_pair_formula(fml: str, grammar: Grammar) -> str:
    formula = parse_isla(
        fml,
        grammar=grammar,
        structural_predicates=STANDARD_STRUCTURAL_PREDICATES,
        semantic_predicates=SEMANTIC_PREDICATES,
    )
    if not isinstance(formula, (ForallFormula, ExistsFormula)):
        return str(unparse_isla(formula))
    src_inner_formula = deepcopy(formula)
    flw_inner_formula = deepcopy(formula)
    src_inner_formula = src_inner_formula.transform(
        MetamorphicTransformer(SOURCE_INPUT_CONST),
    )
    flw_inner_formula = flw_inner_formula.transform(
        MetamorphicTransformer(FOLLOWUP_INPUT_CONST),
    )
    src_wrap = _wrap_isla_formula(src_inner_formula, SOURCE_INPUT_CONST)
    follow_wrap = _wrap_isla_formula(flw_inner_formula, FOLLOWUP_INPUT_CONST)
    forall_formula = ConjunctiveFormula(src_wrap, follow_wrap)
    return str(unparse_isla(forall_formula))
