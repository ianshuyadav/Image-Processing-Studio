from pathlib import Path
import matplotlib.pyplot as plt
import streamlit as st
from components.styles import inject_custom_css
from services.analysis import make_histogram_comparison
from services.image_io import encode_png, get_image_info, load_image, validate_upload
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

st.set_page_config(
    page_title="Image Processing Studio",
    page_icon="🖼️",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_custom_css()

OPERATION_DESCRIPTIONS = {
    "Grayscale": (
        "**How it works:** Converts a 3-channel RGB colour image into a single-channel "
        "8-bit intensity image (0 = black, 255 = white) using luminance-weighted channel mixing."
    ),
    "Image Enhancement (CLAHE)": (
        "**How it works:** Contrast Limited Adaptive Histogram Equalization (CLAHE) divides "
        "the image into small tiles and boosts local contrast while clipping noise amplification. "
        "Colour mode enhances the lightness (L) channel in LAB space to preserve natural colours."
    ),
    "Noise Removal": (
        "**How it works:** Suppresses unwanted grain or speckles. **Gaussian** smooths random noise; "
        "**Median** removes salt-and-pepper dots while keeping sharp edges; **Bilateral** smooths flat "
        "regions without blurring edges; **Non-Local Means** averages similar patches across the image."
    ),
    "Histogram Equalization": (
        "**How it works:** Redistributes pixel intensities globally across the full 0–255 range "
        "to improve contrast in washed-out or underexposed images. Compare the before/after histograms below."
    ),
    "Fourier Transform (DFT)": (
        "**How it works:** Transforms the image from spatial pixels into spatial frequencies and "
        "displays the centered log-magnitude spectrum. The bright center shows low frequencies (smooth "
        "areas), while outer regions represent edges and fine textures. *Note: FFT is the fast algorithm "
        "that computes this exact Discrete Fourier Transform (DFT).*"
    ),
    "Fast Fourier Transform (FFT)": (
        "**How it works:** Uses the Fast Fourier Transform (FFT) algorithm to efficiently compute "
        "the 2D Discrete Fourier Transform (DFT) and render its centered log-magnitude spectrum. "
        "Both FT and FFT produce the same frequency-domain analysis visualization rather than a denoised photo."
    ),
    "Image Restoration (Wiener Filter)": (
        "**How it works:** Applies a local statistical Wiener filter demonstration that estimates "
        "local mean and variance to suppress additive noise. Results depend on noise assumptions and "
        "may slightly soften fine edges."
    ),
}

SPECTRUM_OPERATIONS = {"Fourier Transform (DFT)", "Fast Fourier Transform (FFT)"}


def init_session_state() -> None:
    defaults = {
        "uploaded_image": None,
        "image_meta": None,
        "processed_image": None,
        "last_file_id": None,
        "applied_signature": None,
        "applied_operation": None,
        "applied_params_summary": "",
        "hist_orig_gray": None,
        "hist_proc_gray": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def clear_all_state() -> None:
    st.session_state.uploaded_image = None
    st.session_state.image_meta = None
    st.session_state.last_file_id = None
    reset_processing_result()


def reset_processing_result() -> None:
    st.session_state.processed_image = None
    st.session_state.applied_signature = None
    st.session_state.applied_operation = None
    st.session_state.applied_params_summary = ""
    st.session_state.hist_orig_gray = None
    st.session_state.hist_proc_gray = None


def build_download_filename(original_name: str, operation_name: str) -> str:
    stem = Path(original_name).stem
    slug = (
        operation_name.lower()
        .replace("(", "")
        .replace(")", "")
        .replace(" ", "_")
        .replace("-", "_")
    )
    return f"{stem}_{slug}.png"


init_session_state()

# Top Header with Help / About popover
header_col, info_col = st.columns([5, 1])
with header_col:
    st.markdown(
        """
        <div class="studio-header">
            <h1 class="studio-title">Image Processing Studio</h1>
            <p class="studio-subtitle">Upload, enhance and analyse your images</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with info_col:
    with st.popover("Help & About", use_container_width=True):
        st.markdown("**About Image Processing Studio**")
        st.write(
            "An interactive digital image processing workspace built with Python, "
            "Streamlit, OpenCV, NumPy, SciPy, and Matplotlib."
        )
        st.markdown("**Quick Workflow**")
        st.markdown(
            "1. Upload a JPG, JPEG, or PNG image (up to 10 MB).\n"
            "2. Choose an operation and adjust its parameters.\n"
            "3. Click **Apply Processing** to compare before and after.\n"
            "4. Download the processed PNG or click **Reset**."
        )

# Sidebar
with st.sidebar:
    st.header("1. Upload Image")
    uploaded_file = st.file_uploader(
        "Choose an image (JPG, JPEG, PNG — max 10 MB)",
        type=["jpg", "jpeg", "png"],
        help="Uploaded images remain in memory only for your current session.",
    )

    if uploaded_file is None:
        if st.session_state.uploaded_image is not None:
            clear_all_state()
    else:
        current_file_id = f"{uploaded_file.name}_{uploaded_file.size}"
        if current_file_id != st.session_state.last_file_id:
            is_valid, message = validate_upload(uploaded_file)
            if not is_valid:
                clear_all_state()
                st.error(message)
            else:
                try:
                    rgb_array = load_image(uploaded_file)
                    meta = get_image_info(
                        rgb_array, uploaded_file.name, uploaded_file.size
                    )
                    st.session_state.uploaded_image = rgb_array
                    st.session_state.image_meta = meta
                    st.session_state.last_file_id = current_file_id
                    reset_processing_result()
                    st.success("Image uploaded successfully.")
                except Exception:
                    clear_all_state()
                    st.error("This file could not be read as an image.")

    if st.session_state.uploaded_image is not None:
        st.divider()
        st.header("2. Choose Operation")
        operation = st.selectbox(
            "Select technique",
            options=list(OPERATION_DESCRIPTIONS.keys()),
        )

        st.divider()
        st.header("3. Settings")

        current_params = {"operation": operation}
        params_summary = "Default parameters"

        if operation == "Grayscale":
            st.caption("No parameters required for standard luminance conversion.")
            params_summary = "8-bit single-channel luminance"

        elif operation == "Image Enhancement (CLAHE)":
            color_mode = st.radio(
                "Enhancement target",
                options=["Colour (LAB Lightness)", "Grayscale"],
                horizontal=True,
            )
            clip_limit = st.slider("Clip Limit", 1.0, 4.0, 2.0, step=0.2)
            tile_size = st.slider("Tile Grid Size", 4, 16, 8, step=2)
            brightness = st.slider("Brightness Offset", -50, 50, 0, step=5)
            contrast = st.slider("Contrast Multiplier", 0.5, 1.5, 1.0, step=0.05)

            current_params.update(
                {
                    "color_mode": color_mode,
                    "clip_limit": clip_limit,
                    "tile_size": tile_size,
                    "brightness": brightness,
                    "contrast": contrast,
                }
            )
            params_summary = (
                f"{color_mode} | Clip: {clip_limit:.1f}, Tile: {tile_size}×{tile_size}, "
                f"Brightness: {brightness:+d}, Contrast: {contrast:.2f}×"
            )

        elif operation == "Noise Removal":
            filter_label = st.selectbox(
                "Denoising filter",
                options=["Gaussian", "Median", "Bilateral", "Non-Local Means"],
            )
            current_params["filter"] = filter_label

            if filter_label in ("Gaussian", "Median"):
                kernel = st.select_slider(
                    "Kernel Size (odd)", options=[3, 5, 7], value=5
                )
                current_params["kernel"] = kernel
                params_summary = f"{filter_label} blur | Kernel: {kernel}×{kernel}"

            elif filter_label == "Bilateral":
                diameter = st.slider("Pixel Diameter", 5, 15, 9, step=2)
                sigma = st.slider("Sigma (Colour & Space)", 25, 100, 75, step=5)
                current_params.update({"diameter": diameter, "sigma": sigma})
                params_summary = f"Bilateral | Diameter: {diameter}, Sigma: {sigma}"

            elif filter_label == "Non-Local Means":
                nlm_h = st.slider("Filter Strength (h)", 5, 25, 10, step=1)
                current_params["nlm_h"] = nlm_h
                params_summary = f"Non-Local Means | Strength h={nlm_h} (7×7 / 21×21)"

        elif operation == "Histogram Equalization":
            st.caption("Applies global contrast equalization on grayscale intensity.")
            params_summary = "Global 8-bit grayscale equalization"

        elif operation in SPECTRUM_OPERATIONS:
            st.caption(
                "Computes the centered log-magnitude frequency spectrum from grayscale intensity."
            )
            params_summary = "Centered 2D log-magnitude spectrum (0–255 normalized)"

        elif operation == "Image Restoration (Wiener Filter)":
            wiener_window = st.select_slider(
                "Local Filter Window (odd)", options=[3, 5, 7, 9], value=5
            )
            current_params["wiener_window"] = wiener_window
            params_summary = f"Wiener filter demonstration | Window: {wiener_window}×{wiener_window}"

        current_signature = f"{st.session_state.last_file_id}_{repr(current_params)}"

        st.divider()
        col_apply, col_reset = st.columns(2)
        apply_clicked = col_apply.button(
            "Apply Processing", type="primary", use_container_width=True
        )
        reset_clicked = col_reset.button("Reset", use_container_width=True)

        if reset_clicked:
            reset_processing_result()
            st.rerun()

        if apply_clicked:
            try:
                with st.spinner(f"Running {operation}..."):
                    rgb_img = st.session_state.uploaded_image
                    gray_img = to_grayscale(rgb_img)
                    st.session_state.hist_orig_gray = None
                    st.session_state.hist_proc_gray = None

                    if operation == "Grayscale":
                        result = gray_img

                    elif operation == "Image Enhancement (CLAHE)":
                        if current_params["color_mode"] == "Colour (LAB Lightness)":
                            result = enhance_colour(
                                rgb_img,
                                clip_limit=current_params["clip_limit"],
                                tile_size=current_params["tile_size"],
                                brightness=current_params["brightness"],
                                contrast=current_params["contrast"],
                            )
                        else:
                            result = enhance_clahe(
                                gray_img,
                                clip_limit=current_params["clip_limit"],
                                tile_size=current_params["tile_size"],
                                brightness=current_params["brightness"],
                                contrast=current_params["contrast"],
                            )

                    elif operation == "Noise Removal":
                        method_map = {
                            "Gaussian": "gaussian",
                            "Median": "median",
                            "Bilateral": "bilateral",
                            "Non-Local Means": "nlm",
                        }
                        result = remove_noise(
                            gray_img,
                            method=method_map[current_params["filter"]],
                            kernel_size=current_params.get("kernel", 5),
                            bilateral_d=current_params.get("diameter", 9),
                            bilateral_sigma=current_params.get("sigma", 75),
                            nlm_h=current_params.get("nlm_h", 10),
                        )

                    elif operation == "Histogram Equalization":
                        result = equalize_histogram(gray_img)
                        st.session_state.hist_orig_gray = gray_img
                        st.session_state.hist_proc_gray = result

                    elif operation == "Fourier Transform (DFT)":
                        result = frequency_spectrum(gray_img)

                    elif operation == "Fast Fourier Transform (FFT)":
                        result = fft_spectrum(gray_img)

                    elif operation == "Image Restoration (Wiener Filter)":
                        result = restore_wiener(
                            gray_img, window_size=current_params["wiener_window"]
                        )

                    st.session_state.processed_image = result
                    st.session_state.applied_signature = current_signature
                    st.session_state.applied_operation = operation
                    st.session_state.applied_params_summary = params_summary
            except Exception as exc:
                st.error(f"Processing failed: {exc}")

# Main Workspace
if st.session_state.uploaded_image is None:
    st.info(
        "👈 **Get started:** Upload a JPG, JPEG, or PNG image from the left sidebar "
        "to inspect its metadata and apply image processing techniques."
    )
else:
    meta = st.session_state.image_meta
    is_stale = (
        st.session_state.processed_image is not None
        and st.session_state.applied_signature != current_signature
    )

    # Metadata bar
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Dimensions", f"{meta['width']} × {meta['height']} px")
    m2.metric("Colour Mode", meta["color_mode"])
    m3.metric("File Size", meta["file_size"])
    m4.metric("Selected Operation", operation)

    # Technique explanation box
    st.info(OPERATION_DESCRIPTIONS[operation])

    if is_stale:
        st.warning(
            "Settings or operation changed since the last run. "
            "Click **Apply Processing** in the sidebar to update the output."
        )

    st.divider()

    # Before / After Workspace
    col_orig, col_proc = st.columns(2)
    with col_orig:
        st.subheader("Original Image")
        st.image(
            st.session_state.uploaded_image,
            caption=f"{meta['file_name']} ({meta['width']}×{meta['height']})",
            use_container_width=True,
        )

    with col_proc:
        applied_op = st.session_state.applied_operation
        is_spectrum = applied_op in SPECTRUM_OPERATIONS
        st.subheader("Frequency Magnitude Spectrum" if is_spectrum else "Processed Image")

        if st.session_state.processed_image is None:
            st.info("Configure settings on the left and click **Apply Processing**.")
        else:
            out_img = st.session_state.processed_image
            if is_spectrum:
                caption = (
                    f"{applied_op} — Centered Log-Magnitude Spectrum "
                    f"({out_img.shape[1]}×{out_img.shape[0]})"
                )
            elif applied_op == "Image Restoration (Wiener Filter)":
                caption = (
                    f"Wiener Filter Demonstration — "
                    f"{out_img.shape[1]}×{out_img.shape[0]} (8-bit grayscale)"
                )
            else:
                channel_label = (
                    "8-bit, single-channel grayscale"
                    if out_img.ndim == 2
                    else "RGB, 3-channel colour"
                )
                caption = (
                    f"{applied_op} — {out_img.shape[1]}×{out_img.shape[0]} ({channel_label})"
                )

            st.image(out_img, caption=caption, use_container_width=True)
            st.caption(f"**Applied settings:** {st.session_state.applied_params_summary}")

            # Footer Action: Download PNG for processed image outputs (disabled for frequency spectra)
            if is_spectrum:
                st.caption(
                    "ℹ️ Frequency spectrum is an analysis visualization; image PNG download applies to spatial image outputs."
                )
            else:
                png_bytes = encode_png(out_img)
                download_name = build_download_filename(meta["file_name"], applied_op)
                st.download_button(
                    label="Download PNG",
                    data=png_bytes,
                    file_name=download_name,
                    mime="image/png",
                    type="primary",
                    use_container_width=True,
                )

    # Histogram analysis panel for Histogram Equalization
    if (
        st.session_state.applied_operation == "Histogram Equalization"
        and st.session_state.hist_orig_gray is not None
        and st.session_state.hist_proc_gray is not None
    ):
        st.divider()
        st.subheader("Intensity Distribution Analysis")
        fig = make_histogram_comparison(
            st.session_state.hist_orig_gray, st.session_state.hist_proc_gray
        )
        st.pyplot(fig)
        plt.close(fig)

# Footer
st.markdown(
    '<div class="studio-footer">Built with Python • Streamlit • OpenCV • NumPy • SciPy • Matplotlib</div>',
    unsafe_allow_html=True,
)