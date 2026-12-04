import cv2
import numpy as np
from scipy.signal import wiener


def _ensure_odd_kernel(value: int, allowed: tuple[int, ...] = (3, 5, 7)) -> int:
    """Force kernel size to be a valid odd integer."""
    k = int(value)
    if k % 2 == 0:
        k += 1
    if allowed:
        k = min(allowed, key=lambda x: abs(x - k))
    return max(3, k)


def to_grayscale(rgb_image: np.ndarray) -> np.ndarray:
    """Convert an RGB image to an 8-bit single-channel grayscale array."""
    if rgb_image.ndim == 2:
        return rgb_image.astype(np.uint8)
    return cv2.cvtColor(rgb_image, cv2.COLOR_RGB2GRAY)


def enhance_clahe(
    gray_image: np.ndarray,
    clip_limit: float = 2.0,
    tile_size: int = 8,
    brightness: int = 0,
    contrast: float = 1.0,
) -> np.ndarray:
    """Apply CLAHE local contrast enhancement plus optional brightness/contrast."""
    clahe = cv2.createCLAHE(
        clipLimit=float(clip_limit),
        tileGridSize=(int(tile_size), int(tile_size)),
    )
    enhanced = clahe.apply(gray_image)
    if brightness != 0 or abs(contrast - 1.0) > 1e-3:
        enhanced = cv2.convertScaleAbs(
            enhanced, alpha=float(contrast), beta=int(brightness)
        )
    return enhanced


def enhance_colour(
    rgb_image: np.ndarray,
    clip_limit: float = 2.0,
    tile_size: int = 8,
    brightness: int = 0,
    contrast: float = 1.0,
) -> np.ndarray:
    """Convert RGB to LAB, apply CLAHE on the L channel, and convert back to RGB."""
    lab = cv2.cvtColor(rgb_image, cv2.COLOR_RGB2LAB)
    l_channel, a_channel, b_channel = cv2.split(lab)

    clahe = cv2.createCLAHE(
        clipLimit=float(clip_limit),
        tileGridSize=(int(tile_size), int(tile_size)),
    )
    l_enhanced = clahe.apply(l_channel)
    if brightness != 0 or abs(contrast - 1.0) > 1e-3:
        l_enhanced = cv2.convertScaleAbs(
            l_enhanced, alpha=float(contrast), beta=int(brightness)
        )

    merged_lab = cv2.merge((l_enhanced, a_channel, b_channel))
    return cv2.cvtColor(merged_lab, cv2.COLOR_LAB2RGB)


def remove_noise(
    gray_image: np.ndarray,
    method: str = "median",
    kernel_size: int = 5,
    bilateral_d: int = 9,
    bilateral_sigma: int = 75,
    nlm_h: int = 10,
) -> np.ndarray:
    """Apply Gaussian, Median, Bilateral, or Non-Local Means denoising."""
    method_key = method.lower()

    if method_key == "gaussian":
        k = _ensure_odd_kernel(kernel_size, allowed=(3, 5, 7))
        return cv2.GaussianBlur(gray_image, (k, k), 0)

    if method_key == "median":
        k = _ensure_odd_kernel(kernel_size, allowed=(3, 5, 7))
        return cv2.medianBlur(gray_image, k)

    if method_key == "bilateral":
        d = int(bilateral_d)
        sigma = float(bilateral_sigma)
        return cv2.bilateralFilter(gray_image, d, sigma, sigma)

    if method_key == "nlm":
        return cv2.fastNlMeansDenoising(
            gray_image, None, h=float(nlm_h), templateWindowSize=7, searchWindowSize=21
        )

    raise ValueError(f"Unknown denoising method: {method}")


def equalize_histogram(gray_image: np.ndarray) -> np.ndarray:
    """Apply global histogram equalization to an 8-bit grayscale image."""
    return cv2.equalizeHist(gray_image)


def frequency_spectrum(gray_image: np.ndarray) -> np.ndarray:
    """Compute centered log-magnitude frequency spectrum via 2D DFT/FFT."""
    dft = np.fft.fft2(gray_image.astype(np.float32))
    centered = np.fft.fftshift(dft)
    magnitude = 20.0 * np.log(np.abs(centered) + 1.0)
    normalized = cv2.normalize(magnitude, None, 0, 255, cv2.NORM_MINMAX)
    return normalized.astype(np.uint8)


def fft_spectrum(gray_image: np.ndarray) -> np.ndarray:
    """Compute centered log-magnitude frequency spectrum using FFT."""
    return frequency_spectrum(gray_image)


def restore_wiener(gray_image: np.ndarray, window_size: int = 5) -> np.ndarray:
    """Demonstrate statistical Wiener filtering on a grayscale image."""
    k = _ensure_odd_kernel(window_size, allowed=(3, 5, 7, 9))
    restored = wiener(gray_image.astype(np.float32), mysize=(k, k))
    restored = np.nan_to_num(restored, nan=0.0, posinf=255.0, neginf=0.0)
    return np.clip(restored, 0, 255).astype(np.uint8)