# Prepending a number larger than all elements in the input should ...

HEAP_SORT_INPUT_MR = """
exists int m: (
    forall <integer> i in <_inpSource_>: (
        str.to.int(m) > str.to.int(i)
    ) and
    <_inpFollowUp_> = str.replace(<_inpSource_>, "[", (str.++ (str.++ "[" m) ", "))
)
"""

HEAP_SORT_OUTPUT_MR = """
exists int s: (
    count(<_outSource_>.<HeapSort_OUTPUT>.<array>.<integer-list>, "<integer>", s) and
    exists int f: (
        count(<_outFollowUp_>.<HeapSort_OUTPUT>.<array>.<integer-list>, "<integer>", f) and
        str.to.int(f) = str.to.int(s) + 1
    )
)
"""
