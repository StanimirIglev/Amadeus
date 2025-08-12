# Metamorphic Relation #2: Scaling both arguments by the same factor

# If `a` and `b` are two integers,
# then `gcd(k * a, k * b) = k * gcd(a, b)` for any positive integer `k`.
# For the sake of simplicity, we fix `k` to be 2.

# Input metamorphic relation - Scale
GCD_INPUT_MR = """
    str.to.int(<_inpFollowUp_>.<GCD_INPUT>.<int>[1]) = 2 * str.to.int(<_inpSource_>.<GCD_INPUT>.<int>[1])
    and str.to.int(<_inpFollowUp_>.<GCD_INPUT>.<int>[2]) = 2 * str.to.int(<_inpSource_>.<GCD_INPUT>.<int>[2])
"""

# Output metamorphic relation - Scale
GCD_OUTPUT_MR = """
    <_outSource_>.<GCD_OUTPUT> = "-1" or 
    <_outFollowUp_>.<GCD_OUTPUT> = "-1" or 
    str.to.int(<_outFollowUp_>.<GCD_OUTPUT>) = 2 * str.to.int(<_outSource_>.<GCD_OUTPUT>)
"""
