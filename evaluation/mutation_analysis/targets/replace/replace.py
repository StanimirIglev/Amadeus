def replace(original, old, new):
    # Convert to list of characters for manual processing
    result_chars = []
    i = 0
    original_len = len(original)
    old_len = len(old)

    if old_len == 0:
        return original  # Avoid infinite loop

    while i < original_len:
        match = True
        if i + old_len <= original_len:
            for j in range(old_len):
                if original[i + j] != old[j]:
                    match = False
                    break
        else:
            match = False

        if match:
            # Append characters from new
            for c in new:
                result_chars.append(c)
            i += old_len
        else:
            # Append current character
            result_chars.append(original[i])
            i += 1

    # Convert result list back to string
    return "".join(result_chars)
