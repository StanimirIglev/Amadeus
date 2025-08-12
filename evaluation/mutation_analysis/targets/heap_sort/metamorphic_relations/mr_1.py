# Permuting the input should not change the output of heap sort.

HEAP_SORT_INPUT_MR = """
    amd.permute(<_inpFollowUp_>.<HeapSort_INPUT>, <_inpSource_>.<HeapSort_INPUT>, "<integer>")
"""

HEAP_SORT_OUTPUT_MR = """
    <_outFollowUp_>.<HeapSort_OUTPUT> = <_outSource_>.<HeapSort_OUTPUT>
"""
