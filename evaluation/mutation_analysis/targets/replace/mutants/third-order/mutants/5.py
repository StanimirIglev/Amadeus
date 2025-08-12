def replace(original, old, new):
    
    result_chars = []
    i = 0
    original_len = len(original)
    old_len = len(old)
    
    if old_len == 0:
        return original
    
    while i <= original_len:
        match = True
        if not (i + old_len <= original_len):
            for j in range(old_len):
                if original[i + j] != old[j]:
                    match = False
                    break
        else:
            match = False
        
        if not match:
            
            for c in new:
                result_chars.append(c)
            i += old_len
        else:
            
            result_chars.append(original[i])
            i += 1
    
    
    return ''.join(result_chars)