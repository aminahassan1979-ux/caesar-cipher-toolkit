# chi‑square, pearson, try-all-shifts


from collections import Counter
import string
import numpy as np
import pandas as pd


# function to count letters A–Z in a file and return a dictionary sorted alphabetically
from collections import Counter

def count_letters_sorted_AZ(file_path, encoding="utf-8"):
    # Read the file safely (handles UTF-8 and UTF-8-SIG)
    try:
        with open(file_path, "r", encoding=encoding, newline="") as f:
            text = f.read()
    except UnicodeDecodeError:
        with open(file_path, "r", encoding="utf-8-sig", newline="") as f:
            text = f.read()

    # Count only alphabetic letters (case-insensitive)
    raw_counts = Counter(ch.upper() for ch in text if ch.isalpha())

    # Build COMPLETE A–Z dictionary sorted alphabetically
    counts_AZ = {chr(65+i): raw_counts.get(chr(65+i), 0) for i in range(26)}

    return counts_AZ