import pandas as pd
import numpy as np

def format_scientific(x):
    if x == 0:
        return "0"
    exponent = int(np.floor(np.log10(abs(x))))
    mantissa = x / (10**exponent)
    mantissa = float(f"{mantissa:.6g}")
    if mantissa != 1:
        return f"${mantissa} \\times 10^{{{exponent}}}$"
    else:
        return f"$10^{{{exponent}}}$"

def sensible_fmt(x):
    if not isinstance(x, (float, int, np.floating, np.integer)):
        return x

    if x == 0:
        return "0"

    abs_x = abs(x)

    log10 = np.log10(abs_x)
    if abs(log10 - round(log10)) < 1e-12:
        return format_scientific(x)

    if abs_x < 0.09:
        return format_scientific(x)

    if abs_x > 100:
        return format_scientific(x)

    s = f"{x:.6f}".rstrip("0").rstrip(".")
    return s

for i in [1, 2, 4, 5, 6]:
    df = pd.read_csv(f"tabla_{i}.csv")

    latex_table = df.to_latex(
        index=False,
        float_format=sensible_fmt,
        escape=False
    )

    with open(f"tabla_{i}.txt", "w") as f:
        f.write(latex_table)
