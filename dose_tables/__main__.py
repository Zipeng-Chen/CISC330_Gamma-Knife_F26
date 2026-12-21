import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from .tables import DIAMETER, effective_rate, tables


def generate(spacing, diameter):
    root = Path(__file__).parent
    fig, axes = plt.subplots(1,2, figsize=(10,3.6), layout="constrained")
    print(f"Effective rate per beam {effective_rate():.12f} Gy/min")
    for ax, name, label, table in zip(axes, ("DAF","RDF"), ("Depth from skin", "Radial distance"),
                                      tables(diameter, spacing)):
        data = np.column_stack((table.mm, table.response))
        np.savetxt(root/f"{name}.csv", data, fmt="%.12g", delimiter=",", header="mm,relative", comments="")
        print(name, "mm   relative")
        for x, y in data:
            print(f"{x:8.3f} {y:10.6f}")
        x = table.mm
        if name == "RDF":
            x = np.r_[-x[:0:-1],x]
            ax.set_xticks(np.arange(-3,4)*diameter/4)
            for sign in (-1,1):
                ax.axvline(sign*diameter/2, color="#63707c", ls="--", lw=1)
            label = "Signed transverse offset"
        ax.plot(x,table(abs(x)), color="#006b72", lw=2, marker=".", ms=3)
        ax.set(title=name, xlabel=label+" (mm)", ylabel="Relative response", ylim=(-.04,1.09))
        ax.grid(alpha=.2)
    fig.savefig(root/"profiles.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--spacing", type=float, default=1.)
    parser.add_argument("--diameter", type=float, default=DIAMETER)
    args = parser.parse_args()
    generate(args.spacing, args.diameter)