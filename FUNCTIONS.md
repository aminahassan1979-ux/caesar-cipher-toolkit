# Function Inventory – Caesar Cipher Toolkit

## core.py
### encrypt_Caesar(text, shift)
Shift alphabetic characters by shift (mod 26); preserves case.

### decrypt_Caesar(ciphertext, shift)
Decrypt by calling encrypt_Caesar(ciphertext, -shift).

### encrypt_file(input_path, output_path, shift, encoding='utf-8')
Read plaintext, encrypt it, and write ciphertext.

### decrypt_file(...)
Wrapper applying negative shift.

## stats.py
### count_letters_sorted_AZ(...)
Counts A–Z safely.

## main.py
Workflows: encrypt, auto-decrypt (correlation/chi-square), compare methods, menu.

Helpers: read_text, decrypt_Caesar, pearson_corr, spearman_rank_corr, tokenize_words, dict_hit_rate.
