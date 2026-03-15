

#note to self remeber to run this at terminal window
# py -m pip install pandas scipy matplotlib numpy 

# Preparing the environment: ####################################################start of helper functions and imports
# import libraries
from pathlib import Path
from tokenize import maybe
import pandas as pd
import numpy as np
from scipy.fftpack import dst
from scipy.stats import pearsonr, spearmanr
import matplotlib.pyplot as plt

from caesar.core import decrypt_file, encrypt_file
from caesar.stats import count_letters_sorted_AZ

#####Interctive menus

# ---- Tkinter file dialogs (no window) ----
import tkinter as tk
from tkinter import filedialog
from pathlib import Path

# ---- Tkinter file dialogs (no window) ----
import tkinter as tk
from tkinter import filedialog

#####file Browsing  helper
def pick_file(title="Select a file", filetypes=(("Text files", "*.txt"), ("All files", "*.*"))):
    """
    Show an 'Open' dialog and return the selected file path as string ('' if cancelled).
    Forces the dialog to the front to avoid 'it stopped' confusion.
    """
    root = tk.Tk()
    root.withdraw()
    root.update_idletasks()
    # Bring the dialog to the front:
    root.attributes('-topmost', True)
    root.after(200, lambda: root.attributes('-topmost', False))
    path = filedialog.askopenfilename(title=title, filetypes=filetypes)
    root.destroy()
    return path or ""

#####file saving helper
def save_as_same_dir_with_suffix(src_path: str, suffix_label: str, default_ext=".txt"):
    """
    Build an output path in the same folder: <stem>_<suffix_label><ext>
    e.g., THESECRET GARDEN_encrypted9.txt -> THESECRET GARDEN_encrypted9_Auto_decrypt.txt
    """
    p = Path(src_path)
    ext = p.suffix or default_ext
    return str(p.with_name(f"{p.stem}_{suffix_label}{ext}"))
#####file Save As helper
def pick_save_path(initial_path: str, title="Save As", defaultextension=".txt"):
    """
    Show a 'Save As' dialog starting at initial_path, return chosen path ('' if cancelled).
    """
    root = tk.Tk()
    root.withdraw()
    root.update_idletasks()
    initialdir = str(Path(initial_path).parent)
    initialfile = Path(initial_path).name
    path = filedialog.asksaveasfilename(
        title=title,
        initialdir=initialdir,
        initialfile=initialfile,
        defaultextension=defaultextension,
        filetypes=(("Text files", "*.txt"), ("All files", "*.*")),
        confirmoverwrite=True
    )
    root.destroy()
    return path or ""
# ----End of Tkinter file dialogs 

#####################################################################################start of helper functions and imports
##################################################################################### part 1/menu
#########prompt user to select a file to encrypt, 
# then ask for shift and save encrypted file in the same folder with _encrypted suffix

def prompt_and_encrypt_same_dir():
    print("=== Caesar Encrypt (File) ===")

    # 1) Pick INPUT file via dialog (instead of typing)
    in_path_str = pick_file(title="Select plaintext file to ENCRYPT")
    if not in_path_str:
        print("Cancelled.")
        return
    in_path = Path(in_path_str)  # no need for a while-loop anymore


    # 2) Encrypted file NAME only (no path)
    default_stem = in_path.stem + "_encrypted"
    default_name = default_stem + (in_path.suffix if in_path.suffix else ".txt")
    out_name = input(f'Enter ENCRYPTED FILE NAME only [default: {default_name}]: ').strip().strip('"')
    if not out_name:
        out_name = default_name
    if "." not in Path(out_name).name:
        out_name = out_name + ".txt"
    # Build default out_path (same dir)
    out_path = in_path.parent / out_name
    

    # 3) Shift (fix small typo: use <= not &lt;)
    while True:
        shift_str = input("Enter key (integer, from 1 to 25): ").strip()
        try:
            shift = int(shift_str)
            if 1 <= shift <= 25:
                break
            else:
                print("⚠️ Please enter an integer between 1 and 25.")
        except ValueError:
            print("⚠️ Please enter a valid integer for key.")

    # 4) Encoding (optional)
    encoding = "utf-8"   # or "utf-8-sig" for Notepad files

    # 5) Encrypt
    try:
        encrypt_file(str(in_path), str(out_path), shift=shift, encoding=encoding)
        print(f"✅ Done. Encrypted file written to: {out_path}")
    except Exception as e:
        print(f"❌ Error during encryption: {e}")
#####browse edit end

##################################################################################### End of part 1/menu

##################################################################################### part 3/menu
########## Function to analyze a ciphertext file, compute letter frequencies, correlations,
#  and auto-decrypt using best key

def analyze_and_auto_decrypt():
    """
    Sections:
    1) Load English frequencies CSV
    2) Browse to pick CIPHERTEXT file
    3) Count letters, build Shift_1..Shift_25
    4) Compute Pearson/Spearman correlations, plot
    5) Detect best key (Pearson) and auto-decrypt to _Auto_decrypt in same folder
    """
    # import pandas library and read the CSV file of normal english letter distribution
    import pandas as pd

    df = pd.read_csv("E:\\Assignment\\caesar_tool\\norm_eng_dist.csv")

    #######################


    # Ask user for file path

    #####replacement of mannually entered file path for troubelshooting
    # file_path = input("Enter file to analyze: ").strip().strip('"')
    ######################

    # Ask user to browse for file
    from pathlib import Path

    print("[pick] Opening file dialog…")
    file_path = pick_file(title="Select CIPHERTEXT file to analyze (for correlation)")
    print(f"[pick] Dialog returned: {file_path!r}")
    if not file_path:
        print("Cancelled by user.")
        return  # <--- minimal change: return instead of SystemExit
    p = Path(file_path)
    if not (p.exists() and p.is_file()):
        print("⚠️ The selected path does not exist or is not a file.")
        return  # <--- minimal change: return instead of SystemExit
    ################

    # Call your function to count letters frequency in selected file
    counts = count_letters_sorted_AZ(file_path)

    ####################################
    # import pandas library and add counted letters to new dataframe called df2 and calculate observed percentage
    import pandas as pd

    df2 = df
    df2["Column1"] = df2["Column1"].str.upper()
    # count letters in the encrypted file and add to the new dataframe
    df2["Observed"] = df2["Column1"].map(counts)
    # calculate total letters and observed percentage
    total_letters = sum(counts.values())
    #
    df2["Observed_Percentage"] = (df2["Observed"] / total_letters) * 100

    # Create Shift_1 ... Shift_25 (left-rotate by k)*
    import numpy as np

    # Ensure df2 is ordered alphabetically 
    df2 = df2.sort_values("Column1").reset_index(drop=True)

    # Base vector (A..Z) from Observed_Percentage
    vals = df2["Observed_Percentage"].to_numpy()
    assert len(vals) == 26, "sanity check- Expected 26 rows (A..Z)."
    # loop to create 25 shifts
    for k in range(1, 26):
        df2[f"Shift_{k}"] = np.roll(vals, -k)   # left rotation: A gets B, ..., Z gets A

    ############################################ Calculate correlation

    #make new dataframe to calulate correlation *
    df3 = df2.drop(columns=["Column1","Eng", "Observed", "Observed_Percentage"])
    #print(df3.head())

    #loop correlation for all shifts in new dataframe called corr_df -  need %pip install scipy
    from scipy.stats import pearsonr, spearmanr
    import pandas as pd

    results = []

    # Loop through all shift columns
    for i in range(1, 26):
        shift_col = f"Shift_{i}"
        
        pearson_corr, pearson_p = pearsonr(df3["Percentage"], df3[shift_col])
        spearman_corr, spearman_p = spearmanr(df3["Percentage"], df3[shift_col])
        
        results.append({
            "Shift": shift_col,
            "Pearson": pearson_corr,
            "Spearman": spearman_corr
        })

    # Convert results into a DataFrame
    corr_df = pd.DataFrame(results)

    ################## Visualize Correlation

    # visualize the correlation results need %pip install matplotlib
    import matplotlib.pyplot as plt

    plt.figure(figsize=(12,6))
    plt.bar(corr_df["Shift"], corr_df["Pearson"], label="Pearson", alpha=0.7)
    #plt.bar(corr_df["Shift"], corr_df["Spearman"], label="Spearman", alpha=0.7)
    plt.xticks(rotation=90)
    plt.ylabel("Correlation")
    plt.title("Correlation of Percentage with Shift Columns")
    plt.legend()
    plt.show()
    plt.close()  # ensures the script continues without waiting for you to close a window

    ####################get the key

    # Best Pearson correlation
    best_shift_pearson = corr_df.loc[corr_df["Pearson"].idxmax()]
    best_shift_pearson_key = int(best_shift_pearson["Shift"].split("_")[1])

    ###############decrypt the file using the best key

    from pathlib import Path

    # file_path is already defined, e.g. "E:\\Assignment\\THESECRET GARDEN_encrypted7.txt"
    p = Path(file_path)

    # Build: same folder, same name + _Auto_decrypt + same extension
    suffix = p.suffix if p.suffix else ".txt"
    out_path = p.with_name(f"{p.stem}_Auto_decrypt{suffix}")

    # Call your decrypt function (other params already computed earlier)
    decrypt_file(str(p), str(out_path), shift=best_shift_pearson_key)

    print(f"✅ Decrypted file saved to: {out_path}")
    # Preview the decrypted file (first 400 chars) to verify it looks correct
    try:
        with open(out_path, "r", encoding="utf-8", newline="") as f:
            preview = f.read(400)
        print("\n--- Decrypted preview (first 400 chars) ---")
        print(preview)
        print("-------------------------------------------")
    except Exception as e:
        print(f"Note: couldn't show preview due to: {e}")
############################################################################################## end of part 3/menu

############################################################################################## part 2/menu
########## Function to analyze a ciphertext file, compute chi-square,
#  and auto-decrypt using the best key

def analyze_and_auto_decrypt_chi_square():
    """
    Sections:
    1) Load English frequencies CSV
    2) Browse to pick CIPHERTEXT file
    3) Count letters, build Shift_1..Shift_25 (on Observed COUNTS)
    4) Compute Chi-Square, plot
    5) Detect best key (Chi-Square) and auto-decrypt to _Auto_decrypt in same folder
    """
    # 1) Load English model
    import pandas as pd
    import numpy as np
    import matplotlib.pyplot as plt
    from pathlib import Path

    df = pd.read_csv(r"E:\Assignment\caesar_tool\norm_eng_dist.csv")
    # Expected columns: Column1 (a..z), Eng (counts), Percentage (0..100)

    # 2) Ask user to browse for file
    print("[pick] Opening file dialog…")
    file_path = pick_file(title="Select CIPHERTEXT file to analyze (chi-square)")
    print(f"[pick] Dialog returned: {file_path!r}")
    if not file_path:
        print("Cancelled by user.")
        return
    p = Path(file_path)
    if not (p.exists() and p.is_file()):
        print("⚠️ The selected path does not exist or is not a file.")
        return

    # 3) Count letters A–Z from selected file (uses your function)
    counts = count_letters_sorted_AZ(file_path)  # dict {'A':nA, ..., 'Z':nZ}
    total_letters = sum(counts.values())
    if total_letters == 0:
        print("⚠️ No A–Z letters found in the file. Aborting.")
        return

    # 4) Prepare df2 (observed & expected) and shifts (on COUNTS)
    df2 = df.copy()
    df2["Column1"] = df2["Column1"].str.upper()
    df2 = df2.sort_values("Column1").reset_index(drop=True)

    # Observed COUNTS per letter
    df2["Observed"] = df2["Column1"].map(counts).fillna(0).astype(int)

    # Expected COUNTS per letter: E_i = (Percentage_i / 100) * N
    df2["Expected"] = (df2["Percentage"].astype(float) / 100.0) * float(total_letters)

    # Build Shift_1..Shift_25 as LEFT rotations of Observed COUNTS
    vals = df2["Observed"].to_numpy(dtype=float)
    assert len(vals) == 26, "sanity check - Expected 26 rows (A..Z)."
    for k in range(1, 26):
        df2[f"Shift_{k}"] = np.roll(vals, -k)   # A gets B, ..., Z gets A

    ############################################ Compute Chi-Square for each shift

    E = df2["Expected"].to_numpy(dtype=float)   # expected COUNTS
    results = []

    # Loop through all shift columns (k = 1..25)
    for i in range(1, 26):
        shift_col = f"Shift_{i}"
        O = df2[shift_col].to_numpy(dtype=float)  # observed COUNTS for this shift

        # Chi-Square: sum((O - E)^2 / E), guarding E=0
        with np.errstate(divide='ignore', invalid='ignore'):
            contrib = np.where(E > 0, (O - E) ** 2 / E, 0.0)
        chi_total = float(np.nansum(contrib))

        results.append({
            "Shift": shift_col,
            "ChiSquare": chi_total
        })

    # Convert results into a DataFrame
    chi_df = pd.DataFrame(results).sort_values("ChiSquare", ascending=True).reset_index(drop=True)

    ################## Visualize Chi-Square

    plt.figure(figsize=(12,6))
    plt.bar(chi_df["Shift"], chi_df["ChiSquare"], label="Chi-Square", alpha=0.8, color="#2ca02c")
    plt.xticks(rotation=90)
    plt.ylabel("Chi-Square (lower is better)")
    plt.title("Chi-Square of Expected (English %) vs Shifted Observed COUNTS")
    plt.legend()
    plt.show()
    plt.close()  # ensures the script continues after closing the window

    #################### Get the key (minimum Chi-Square)

    best_shift_row = chi_df.loc[chi_df["ChiSquare"].idxmin()]
    best_shift_chi_key = int(best_shift_row["Shift"].split("_")[1])
    print("\nTop 5 shifts by Chi-Square (lower is better):")
    print(chi_df.head(5).to_string(index=False))
    print(f"\nBest shift by Chi-Square: k={best_shift_chi_key} (chi-square={best_shift_row['ChiSquare']:.3f})")

    ############### Decrypt the file using the best key (your decrypt function)

    # file_path is already defined, e.g. "E:\\Assignment\\THESECRET GARDEN_encrypted7.txt"
    suffix = p.suffix if p.suffix else ".txt"
    out_path = p.with_name(f"{p.stem}_Auto_decrypt{suffix}")

    decrypt_file(str(p), str(out_path), shift=best_shift_chi_key)
    print(f"✅ Decrypted file saved to: {out_path}")
    # Preview the decrypted file (first 400 chars) to verify it looks correct
    try:
        with open(out_path, "r", encoding="utf-8", newline="") as f:
            preview = f.read(400)
        print("\n--- Decrypted preview (first 400 chars) ---")
        print(preview)
        print("-------------------------------------------")
    except Exception as e:
        print(f"Note: couldn't show preview due to: {e}")
##############################################################################################################end of part 2/menu

##############################################################################################################part 4
def compare_correlation_vs_chisquare():
    """
    Does 8 comparison approaches between Correlation and Chi-Square to pick Caesar key.
    PLUS: Short-text mode for very short inputs:
      • If total_letters < 30 → generate 26 candidates (plaintext + dict hit-rate).
      • If all hit-rates = 0 → ask user to pick a key manually.
      • Decrypt using the chosen key and return (skip the rest).
    """
    # --- Imports (local to function) ---
    import numpy as np
    import pandas as pd
    import matplotlib.pyplot as plt
    import re
    from pathlib import Path

    # ---------- Small helpers ----------
    def read_text(path, encoding="utf-8"):
        try:
            with open(path, "r", encoding=encoding, newline="") as f:
                return f.read()
        except UnicodeDecodeError:
            with open(path, "r", encoding="utf-8-sig", newline="") as f:
                return f.read()

    def decrypt_Caesar(text, shift):
        out = []
        k = shift % 26
        for ch in text:
            if 'A' <= ch <= 'Z':
                out.append(chr((ord(ch)-65 - k) % 26 + 65))
            elif 'a' <= ch <= 'z':
                out.append(chr((ord(ch)-97 - k) % 26 + 97))
            else:
                out.append(ch)
        return ''.join(out)

    def pearson_corr(x, y):
        x = np.asarray(x, float)
        y = np.asarray(y, float)
        sx = x.std()
        sy = y.std()
        if sx == 0 or sy == 0:
            return 0.0
        return float(((x - x.mean()) * (y - y.mean())).mean() / (sx * sy))

    def ranks_from_values(v, higher_is_better=True):
        v = np.asarray(v, float)
        idx = np.argsort(v)  # ascending
        if higher_is_better:
            idx = np.argsort(-v)  # descending
        ranks = np.empty_like(idx, dtype=float)
        ranks[idx] = np.arange(1, len(v) + 1)
        return ranks

    def spearman_rank_corr(v1, v2, h1=True, h2=True):
        r1 = ranks_from_values(v1, higher_is_better=h1)
        r2 = ranks_from_values(v2, higher_is_better=h2)
        return pearson_corr(r1, r2)

    def tokenize_words(text):
        return re.findall(r"[A-Za-z]+", text)

    # ---------- Dictionary ----------
    # Load your 20k list once; keep set for O(1) lookups
    COMMON_WORDS = set(word.strip().lower()
                       for word in open(r"E:\Assignment\caesar_tool\20k.txt", "r", encoding="utf-8")
                       if re.fullmatch(r"[A-Za-z]+", word.strip()))
    print(f"Total unique words listed in Dictionary: {len(COMMON_WORDS)}")

    def dict_hit_rate(plaintext):
        words = tokenize_words(plaintext.lower())
        if not words:
            return 0.0
        hits = sum(1 for w in words if w in COMMON_WORDS)
        return hits / len(words)

    # ---------- 1) English model CSV ----------
    csv_path = r"E:\Assignment\caesar_tool\norm_eng_dist.csv"
    df = pd.read_csv(csv_path)  # expected: Column1, Eng, Percentage

    # ---------- 2) Pick ciphertext ----------
    print("[pick] Opening file dialog…")
    file_path = pick_file(title="Select CIPHERTEXT file to analyze ")
    print(f"[pick] Selected: {file_path!r}")
    if not file_path:
        print("Cancelled by user.")
        return
    p = Path(file_path)
    if not p.exists() or not p.is_file():
        print("⚠️ Path does not exist or is not a file.")
        return

    # ---------- 2a) Short-text mode gate ----------
    ciphertext = read_text(p)
    letters_only = [ch for ch in ciphertext if ch.isalpha()]
    N_letters = len(letters_only)

    if N_letters < 30:
        print(f"\n🔎 Short Text Mode Activated (letters = {N_letters} < 30)")
        print("Generating 26 candidates (plaintext + dictionary hit-rate)…\n")

        candidates = []
        for k in range(26):
            pt = decrypt_Caesar(ciphertext, k)
            hit = dict_hit_rate(pt)
            preview = re.sub(r"\s+", " ", pt).strip()[:100]
            candidates.append({
                "k": k,
                "plaintext": pt,
                "hit_rate": hit,
                "preview": preview
            })

        # Save a small CSV with candidates (optional; nice for TA)
        try:
            short_csv = p.with_name(f"{p.stem}_shortmode_candidates.csv")
            pd.DataFrame(candidates).to_csv(short_csv, index=False)
            print(f"🧾 Saved candidates: {short_csv}")
        except Exception as e:
            print(f"(note) Could not save short-mode candidates CSV: {e}")

        max_hit = max(c["hit_rate"] for c in candidates)
        if max_hit == 0.0:
            # Offer manual pick
            print("⚠️ All dictionary hit-rates are 0. Please pick the correct plaintext manually.\n")
            for c in candidates:
                print(f"k={c['k']:2d} | {c['preview']}")
            while True:
                try:
                    user_k = int(input("\nEnter the key k you want to use (0-25): ").strip())
                    if 0 <= user_k <= 25:
                        chosen_k = user_k
                        break
                except ValueError:
                    pass
                print("Invalid input. Try again.")
        else:
            best = max(candidates, key=lambda c: c["hit_rate"])
            chosen_k = best["k"]
            print(f"✅ Best key by dictionary hit-rate: k={chosen_k}")
            print(f"Hit-rate = {best['hit_rate']:.3f}")
            print(f"Preview  = {best['preview']}")

        # Save the final decryption and RETURN (skip rest of pipeline)
        suffix = p.suffix if p.suffix else ".txt"
        out_final = p.with_name(f"{p.stem}_Auto_decrypt_FINAL{suffix}")
        try:
            # If you have decrypt_file imported, use it; otherwise write plaintext directly.
            try:
                decrypt_file(str(p), str(out_final), shift=chosen_k)  # uses your project helper if available
            except Exception:
                final_pt = decrypt_Caesar(ciphertext, chosen_k)
                Path(out_final).write_text(final_pt, encoding="utf-8", newline="")
            print(f"\n📝 Decrypted file saved to: {out_final}")
        except Exception as e:
            print(f"❌ Could not save final decrypted file: {e}")
        return

    # ---------- 3) Count letters A..Z (normal path) ----------
    counts = count_letters_sorted_AZ(file_path)  # dict {'A':nA, ..., 'Z':nZ}
    N = int(sum(counts.values()))
    if N == 0:
        print("⚠️ No A–Z letters found. Aborting.")
        return

    # ---------- 4) Build df2 with Observed (counts) & Expected (counts) ----------
    df2 = df.copy()
    df2["Column1"] = df2["Column1"].str.upper()
    df2 = df2.sort_values("Column1").reset_index(drop=True)
    df2["Observed"] = df2["Column1"].map(counts).fillna(0).astype(int)
    df2["Expected"] = (df2["Percentage"].astype(float) / 100.0) * float(N)

    # Shift on COUNTS for Chi-Square (0..25; left rotation)
    obs_counts = df2["Observed"].to_numpy(dtype=float)
    for k in range(26):
        df2[f"Shift_{k}"] = np.roll(obs_counts, -k)

    # ---------- 5) Build percentage shifts for Correlation ----------
    obs_pct = (df2["Observed"].to_numpy(dtype=float) / float(N)) * 100.0
    eng_pct = df2["Percentage"].to_numpy(dtype=float)
    for k in range(26):
        df2[f"ShiftPct_{k}"] = np.roll(obs_pct, -k)

    # ---------- 6) Score all shifts ----------
    # 6a) Chi-Square: lower is better
    E = df2["Expected"].to_numpy(dtype=float)
    chi_rows = []
    for k in range(26):
        O = df2[f"Shift_{k}"].to_numpy(dtype=float)
        with np.errstate(divide='ignore', invalid='ignore'):
            contrib = np.where(E > 0, (O - E) ** 2 / E, 0.0)
        chi = float(np.nansum(contrib))
        chi_rows.append((k, chi))
    chi_df = pd.DataFrame(chi_rows, columns=["k", "ChiSquare"]).sort_values("ChiSquare").reset_index(drop=True)

    # 6b) Correlation (Pearson): higher is better
    corr_rows = []
    for k in range(26):
        r = pearson_corr(eng_pct, df2[f"ShiftPct_{k}"].to_numpy(dtype=float))
        corr_rows.append((k, r))
    corr_df = pd.DataFrame(corr_rows, columns=["k", "Pearson"]).sort_values("Pearson", ascending=False).reset_index(drop=True)

    # ---------- Save per-shift CSVs ----------
    out_chi_csv = p.with_name(f"{p.stem}_chi_square_by_shift.csv")
    out_corr_csv = p.with_name(f"{p.stem}_correlation_by_shift.csv")
    chi_df.to_csv(out_chi_csv, index=False)
    corr_df.to_csv(out_corr_csv, index=False)
    print(f"🧾 Saved: {out_chi_csv}")
    print(f"🧾 Saved: {out_corr_csv}")

    # ---------- 7) The 8 comparison approaches ----------
    # (1) Winners side-by-side
    k_chi   = int(chi_df.iloc[0]["k"])
    best_x2 = float(chi_df.iloc[0]["ChiSquare"])
    k_corr  = int(corr_df.iloc[0]["k"])
    best_r  = float(corr_df.iloc[0]["Pearson"])
    print(f"\n(1) Winners:")
    print(f"    • Chi-Square winner: k={k_chi}  (χ²={best_x2:.3f})")
    print(f"    • Correlation winner: k={k_corr}  (r={best_r:.6f})")

    # (2) Confidence margins
    second_x2 = float(chi_df.iloc[1]["ChiSquare"]) if len(chi_df) > 1 else best_x2
    margin_chi = (second_x2 - best_x2) / (best_x2 + 1e-12)
    second_r   = float(corr_df.iloc[1]["Pearson"]) if len(corr_df) > 1 else best_r
    margin_corr = (best_r - second_r) / (abs(best_r) + 1e-12)
    print(f"\n(2) Confidence margins:")
    print(f"    • χ² margin: {(margin_chi*100):.2f}%  (bigger is better)")
    print(f"    • r  margin: {(margin_corr*100):.2f}%  (bigger is better)")

    # (3)-1 Visual comparison line plot (saved; non-blocking)
    out_plot = p.with_name(f"{p.stem}_compare_corr_vs_chi.png")
    fig, ax1 = plt.subplots(figsize=(12,5))
    ax1.plot(corr_df["k"], corr_df["Pearson"], "o-", color="#1f77b4", label="Pearson ↑")
    ax1.set_xlabel("Shift k")
    ax1.set_ylabel("Pearson", color="#1f77b4")
    ax1.tick_params(axis='y', labelcolor="#1f77b4")
    ax1.set_xticks(list(range(0,26)))
    ax2 = ax1.twinx()
    ax2.plot(chi_df["k"], chi_df["ChiSquare"], "s-", color="#2ca02c", label="Chi-Square ↓")
    ax2.set_ylabel("Chi-Square", color="#2ca02c")
    ax2.tick_params(axis='y', labelcolor="#2ca02c")
    plt.title("Pearson (↑ best) vs Chi-Square (↓ best) by shift k")
    fig.tight_layout()
    plt.savefig(out_plot, dpi=150)
    plt.close()
    print(f"(3) 📊 Saved comparison Line plot to: {out_plot}")

    # (3)-2 Visual comparison bar plot
    out_plot = p.with_name(f"{p.stem}_compare_corr_vs_chi_bar.png")
    fig, ax1 = plt.subplots(figsize=(12,5))
    ax1.bar(corr_df["k"], corr_df["Pearson"], color="#1f77b4", alpha=0.6, label="Pearson ↑")
    ax1.set_xlabel("Shift k")
    ax1.set_ylabel("Pearson", color="#1f77b4")
    ax1.tick_params(axis='y', labelcolor="#1f77b4")
    ax1.set_xticks(list(range(0,26)))
    ax2 = ax1.twinx()
    ax2.bar(chi_df["k"], chi_df["ChiSquare"], color="#2ca02c", alpha=0.6, label="Chi-Square ↓")
    ax2.set_ylabel("Chi-Square", color="#2ca02c")
    ax2.tick_params(axis='y', labelcolor="#2ca02c")
    plt.title("Pearson (↑ best) vs Chi-Square (↓ best) by shift k — Bar Plot")
    fig.tight_layout()
    plt.savefig(out_plot, dpi=150)
    plt.close()
    print(f"(3) 📊 Saved bar Plot comparison plot to: {out_plot}")

    # (4) Rank agreement (Spearman)
    chi_all  = chi_df.sort_values("k")["ChiSquare"].to_numpy(float)
    corr_all = corr_df.sort_values("k")["Pearson"].to_numpy(float)
    rho = spearman_rank_corr(corr_all, chi_all, h1=True, h2=False)
    print(f"(4) Spearman rank correlation between methods: ρ={rho:.3f} (1.0 means perfect agreement)")

    # (5) Auto decision rule
    if margin_chi >= 0.15:
        chosen_k = k_chi
        reason = "Chi‑Square has strong margin (>=15%)."
    elif (N >= 500) and (margin_corr >= 0.30):
        chosen_k = k_corr
        reason = "Very long text and Correlation has strong margin (>=30%)."
    else:
        chosen_k = k_chi
        reason = "Defaulting to Chi‑Square for robustness on short/noisy texts."
    print(f"(5) Auto decision → chosen k={chosen_k}  — {reason}  (N={N})")

    # (6) Human inspection previews (decrypt both winners)
    suffix = p.suffix if p.suffix else ".txt"
    out_chi_path  = p.with_name(f"{p.stem}_Auto_decrypt_CHI{suffix}")
    out_corr_path = p.with_name(f"{p.stem}_Auto_decrypt_CORR{suffix}")
    try:
        decrypt_file(str(p), str(out_chi_path),  shift=k_chi)
        decrypt_file(str(p), str(out_corr_path), shift=k_corr)
        pt_chi  = read_text(out_chi_path)[:400]
        pt_corr = read_text(out_corr_path)[:400]
        print("\n(6) Preview (CHI, first 400 chars):")
        print(pt_chi)
        print("\n(6) Preview (CORR, first 400 chars):")
        print(pt_corr)
    except Exception as e:
        print(f"(6) Preview note: couldn't create or read previews due to: {e}")

    # (7) Dictionary hit-rate comparison
    try:
        full_chi  = read_text(out_chi_path)
        full_corr = read_text(out_corr_path)
        hit_chi   = dict_hit_rate(full_chi)
        hit_corr  = dict_hit_rate(full_corr)
        print(f"\n(7) Dictionary hit‑rate:")
        print(f"    • CHI  decrypted hit‑rate: {hit_chi:.2%}")
        print(f"    • CORR decrypted hit‑rate: {hit_corr:.2%}")
    except Exception as e:
        print(f"(7) Hit-rate note: couldn't compute due to: {e}")

    # (8) Explanation if disagreement
    if k_chi != k_corr:
        print("\n(8) Methods disagree:")
        print("    • Correlation measures shape similarity and can be misled by one or two dominant letters,")
        print("      especially on short ciphertexts;")
        print("    • Chi‑Square compares observed vs expected counts and is more sensitive to deviations,")
        print("      which usually makes it more reliable for Caesar detection.")
    else:
        print("\n(8) Methods agree: both picked the same k.")

    # ---------- Final: decrypt using chosen key ----------
    out_final = p.with_name(f"{p.stem}_Auto_decrypt_FINAL{suffix}")
    try:
        decrypt_file(str(p), str(out_final), shift=chosen_k)
        print(f"\n✅ Final decrypted file saved to: {out_final}")
        print("   (Also kept CHI and CORR preview outputs for comparison.)")
    except Exception as e:
        print(f"❌ Could not save final decrypted file: {e}")
 ###################################################################################### end of compare function   

##############################################Choice menu for users to select encrypt, decrypt, or exit

def menu():
    while True:
        print("\n=== Caesar Toolkit ===")
        print("1) Encrypt a plain text file")
        print("2) Decrypt an encrypted file using chi-square (unknown key)")
        print("3) Decrypt an encrypted file using correlation (unknown key)")
        print("4) Compare correlation vs chi-square results (for same file)")
        print("5) Exit")
        choice = input("Choose: ").strip()

        if choice == "1":
            prompt_and_encrypt_same_dir()
        elif choice == "2":
            analyze_and_auto_decrypt_chi_square()
        elif choice == "3":
            analyze_and_auto_decrypt()
        elif choice == "4":
            compare_correlation_vs_chisquare()
        elif choice == "5":
            print("Bye!")
            break
        else:
            print("⚠️ Invalid choice.")

if __name__ == "__main__":
    menu()

    