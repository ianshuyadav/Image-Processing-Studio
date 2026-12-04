import matplotlib.pyplot as plt
import numpy as np


def make_histogram_comparison(
    original_gray: np.ndarray, processed_gray: np.ndarray
) -> plt.Figure:
    """Create a side-by-side Matplotlib figure comparing before and after pixel histograms."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), dpi=120)
    fig.patch.set_facecolor("#FFFFFF")

    panels = [
        (axes[0], original_gray, "Original Intensity Histogram", "#65738A"),
        (axes[1], processed_gray, "Equalized Intensity Histogram", "#315EAA"),
    ]

    for ax, img, title, color in panels:
        ax.hist(img.ravel(), bins=256, range=(0, 256), color=color, alpha=0.85)
        ax.set_title(title, fontsize=10.5, fontweight="bold", color="#17243A", pad=8)
        ax.set_xlabel("Pixel Intensity (0–255)", fontsize=9, color="#65738A")
        ax.set_ylabel("Pixel Count", fontsize=9, color="#65738A")
        ax.set_xlim(0, 255)
        ax.grid(True, linestyle="--", alpha=0.35, color="#CBD5E1")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.tick_params(colors="#65738A", labelsize=8)

    plt.tight_layout()
    return fig