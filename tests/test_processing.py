import numpy as np
from services.image_io import encode_png
from services.processing import (
    enhance_clahe,
    enhance_colour,
    equalize_histogram,
    fft_spectrum,
    frequency_spectrum,
    remove_noise,
    restore_wiener,
    to_grayscale,
)


def _sample_rgb() -> np.ndarray:
    rng = np.random.default_rng(42)
    return rng.integers(0, 256, size=(64, 80, 3), dtype=np.uint8)


def test_grayscale_conversion():
    rgb = _sample_rgb()
    gray = to_grayscale(rgb)
    assert gray.shape == (64, 80)
    assert gray.dtype == np.uint8


def test_clahe_gray_and_colour():
    rgb = _sample_rgb()
    gray = to_grayscale(rgb)
    out_gray = enhance_clahe(gray, clip_limit=2.0, tile_size=8)
    out_rgb = enhance_colour(rgb, clip_limit=2.0, tile_size=8)
    assert out_gray.shape == (64, 80)
    assert out_rgb.shape == (64, 80, 3)


def test_denoising_methods_preserve_shape():
    gray = to_grayscale(_sample_rgb())
    for method in ("gaussian", "median", "bilateral", "nlm"):
        out = remove_noise(gray, method=method, kernel_size=4)  # even value auto-corrected
        assert out.shape == gray.shape
        assert out.dtype == np.uint8


def test_fft_and_wiener_and_histogram():
    gray = to_grayscale(_sample_rgb())
    spec1 = frequency_spectrum(gray)
    spec2 = fft_spectrum(gray)
    wiener_out = restore_wiener(gray, window_size=5)
    eq_out = equalize_histogram(gray)
    assert np.array_equal(spec1, spec2)
    assert wiener_out.shape == gray.shape
    assert eq_out.shape == gray.shape


def test_encode_png():
    gray = to_grayscale(_sample_rgb())
    data = encode_png(gray)
    assert data.startswith(b"\x89PNG\r\n\x1a\n")