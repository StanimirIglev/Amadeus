# Metamorphic Relation #1: Commutativity
# If `a` and `b` are two integers, then `gcd(a, b) = gcd(b, a)`.

# Input metamorphic relation - Swap
GCD_INPUT_MR = """
    <_inpFollowUp_>.<GCD_INPUT>.<int>[1] = <_inpSource_>.<GCD_INPUT>.<int>[2]
    and <_inpFollowUp_>.<GCD_INPUT>.<int>[2] = <_inpSource_>.<GCD_INPUT>.<int>[1]
"""

# Output metamorphic relation - Equivalence
GCD_OUTPUT_MR = """
    <_outFollowUp_>.<GCD_OUTPUT> = <_outSource_>.<GCD_OUTPUT>
"""
