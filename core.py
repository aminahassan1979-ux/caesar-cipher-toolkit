# encrypt/decrypt + file helpers

from pathlib import Path

# function to encrypt text using Caesar cipher
def encrypt_Caesar(text, shift):
    result = ""
    for char in text:
        if char.isalpha():
            shift_amount = shift % 26 # Ensure the shift is within the range of the alphabet
            if char.islower():
                base = ord('a')
            else:
                base = ord('A')
            result += chr((ord(char) - base + shift_amount) % 26 + base)
        else:
            result += char
    return result


# function to decrypt text using Caesar cipher with known key
def decrypt_Caesar(ciphertext, shift):
    return encrypt_Caesar(ciphertext, -shift)


# function to read a file, encrypt its contents, and write to a new file
def encrypt_file(input_path, output_path, shift, encoding="utf-8"):
    # For files saved via Notepad on Windows, 'utf-8' or 'utf-8-sig' both work.
    with open(input_path, "r", encoding=encoding, newline="") as f_in:
        plaintext = f_in.read()

    ciphertext = encrypt_Caesar(plaintext, shift)

    # newline="" preserves original line endings (Windows \r\n vs Unix \n)
    with open(output_path, "w", encoding=encoding, newline="") as f_out:
        f_out.write(ciphertext)


# function to read a file, decrypt its contents, and write to a new file given known key
def decrypt_file(input_path, output_path, shift, encoding="utf-8"):
    return encrypt_file(input_path, output_path, -shift, encoding)

