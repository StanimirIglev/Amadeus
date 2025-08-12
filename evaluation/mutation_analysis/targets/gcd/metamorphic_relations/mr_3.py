# Metarmorphic Relation #3: Adding a multiple of one argument to the other

# If `a` and `b` are two integers, then `gcd(a, a + b) = gcd(a, b)`.

# Input metamorphic relation - Add
GCD_INPUT_MR = """
    str.to.int(<_inpFollowUp_>.<GCD_INPUT>.<int>[2]) = str.to.int(<_inpSource_>.<GCD_INPUT>.<int>[2]) + str.to.int(<_inpSource_>.<GCD_INPUT>.<int>[1])
    and str.to.int(<_inpFollowUp_>.<GCD_INPUT>.<int>[1]) = str.to.int(<_inpSource_>.<GCD_INPUT>.<int>[1])
"""

# Output metamorphic relation - Equivalence
GCD_OUTPUT_MR = """
    <_outFollowUp_>.<GCD_OUTPUT> = <_outSource_>.<GCD_OUTPUT>
"""
