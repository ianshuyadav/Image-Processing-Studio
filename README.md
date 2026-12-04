# Image Processing Studio

A modular, interactive digital image processing web application built with **Python**, **Streamlit**, **OpenCV**, **NumPy**, **SciPy**, and **Matplotlib**. Designed for learning, experimentation, and academic demonstrations, it enables users to upload images, apply spatial and frequency-domain operations, inspect statistical plots, and download processed results as PNG files.

---

## 1. Abstract & Problem Statement

**Problem Statement:** Students and beginners learning digital image processing often struggle to visualize how mathematical filters, contrast transformations, and frequency transforms alter real images without writing repetitive boilerplate scripts.

**Solution:** **Image Processing Studio** provides a clean, browser-based studio where users upload an image once in memory, adjust technique parameters interactively, compare the original and processed images side by side, examine histograms and frequency spectra, and download processed outputs.

---

## 2. Primary Objectives

* Validate and decode **JPG, JPEG, and PNG** uploads safely in memory without permanent disk storage.
* Provide core spatial and frequency-domain techniques:
  * **Grayscale Conversion** (8-bit luminance)
  * **Local Contrast Enhancement (CLAHE)** in both RGB (LAB Lightness) and Grayscale modes, plus brightness/contrast controls
  * **Noise Removal** via Gaussian, Median, Bilateral, and Non-Local Means filters
  * **Global Histogram Equalization** with before/after pixel intensity histograms
  * **Fourier Transform (DFT) & Fast Fourier Transform (FFT)** centered log-magnitude frequency spectrum visualization
  * **Image Restoration** via a local statistical Wiener filter demonstration
* Present plain-language explanations for every technique directly inside the UI.
* Export processed spatial images as lossless **PNG** files.

---

## 3. Technology Stack

| Layer | Technology | Responsibility |
| :--- | :--- | :--- |
| **Language** | Python 3.10+ | Core application and numerical logic |
| **Frontend UI** | Streamlit | File upload, sidebar controls, responsive layout, and downloads |
| **Image Processing** | OpenCV (`opencv-python`) | Colour-space conversions, CLAHE, denoising filters, and histogram equalization |
| **Numerical Computing** | NumPy | Multi-dimensional array operations and 2D FFT / shift computations |
| **Restoration** | SciPy (`scipy.signal`) | Statistical Wiener filter implementation |
| **Visualizations** | Matplotlib | Side-by-side intensity histogram plots |
| **Image I/O** | Pillow (`PIL`) | Safe format verification, RGB decoding, and PNG byte encoding |

---

## 4. System Architecture & Project Structure

The application follows a layered architecture separating UI components, input validation/export, processing algorithms, and visual analytics:

```text
image_processing_studio/
├── app.py                     # Streamlit entry point, session state & workspace layout
├── requirements.txt           # Project dependencies
├── README.md                  # Setup guide, architecture & documentation
├── services/
│   ├── __init__.py
│   ├── image_io.py            # Upload validation, RGB decoding, metadata & PNG encoding
│   ├── processing.py          # Grayscale, CLAHE, denoising, FFT, Wiener & equalization
│   └── analysis.py            # Matplotlib before/after histogram generation
├── components/
│   ├── __init__.py
│   └── styles.py              # Design tokens, card styling & mobile responsive CSS
└── tests/
    └── test_processing.py     # Automated unit tests for core processing & I/O