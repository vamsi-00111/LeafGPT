import streamlit as st
import numpy as np
from PIL import Image

from helper.predict import Predict


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="LeafGPT - Plant Disease Detection",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# Custom CSS
# --------------------------------------------------

st.markdown("""
<style>

.main-title {
    font-size: 42px;
    font-weight: 700;
    text-align: center;
    margin-bottom: 5px;
}

.subtitle {
    text-align: center;
    font-size: 18px;
    color: #666;
    margin-bottom: 30px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# Title
# --------------------------------------------------

st.markdown(
    '<div class="main-title">🌿 LeafGPT</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'AI-powered plant disease detection'
    '</div>',
    unsafe_allow_html=True
)


# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:

    st.header("⚙️ Settings")

    confidence = st.slider(
        "Confidence Threshold",
        min_value=0.1,
        max_value=1.0,
        value=0.5,
        step=0.05
    )

    st.divider()

    st.markdown("### About")

    st.write(
        """
        Upload a plant image and LeafGPT will identify
        possible plant diseases using a Faster R-CNN model.
        """
    )


# --------------------------------------------------
# Model
# --------------------------------------------------

MODEL_PATH = "best_model.pth"


# --------------------------------------------------
# Image Upload
# --------------------------------------------------

uploaded_file = st.file_uploader(
    "📤 Upload a plant image",
    type=["jpg", "jpeg", "png"],
    help="Upload a clear image of a plant leaf."
)


# --------------------------------------------------
# Prediction
# --------------------------------------------------

if uploaded_file is not None:

    # Read image
    image = Image.open(uploaded_file).convert("RGB")

    img_array = np.array(image)

    # --------------------------------------------------
    # Display Original Image
    # --------------------------------------------------

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("📷 Original Image")

        st.image(
            image,
            use_container_width=True
        )

    # --------------------------------------------------
    # Prediction
    # --------------------------------------------------

    with st.spinner("🔍 Analyzing the plant..."):

        predictor = Predict(
            model_path=MODEL_PATH,
            img_array=img_array
        )

        predictions = predictor.predicted_results

    # --------------------------------------------------
    # Draw Detection Boxes
    # --------------------------------------------------

    result_image = predictor.draw_boxes(
        predictions,
        confidence
    )

    # --------------------------------------------------
    # Display Result
    # --------------------------------------------------

    with col2:

        st.subheader("🎯 Detection Result")

        st.image(
            result_image,
            use_container_width=True
        )


    # --------------------------------------------------
    # Extract Predictions
    # --------------------------------------------------

    labels = predictions[0]["labels"]
    scores = predictions[0]["scores"]


    # --------------------------------------------------
    # Keep Highest Score Per Disease
    # --------------------------------------------------

    best_detections = {}

    for label, score in zip(labels, scores):

        score_value = score.item()

        # Apply confidence threshold
        if score_value < confidence:
            continue

        label_id = label.item()

        disease = predictor.classes[label_id]

        # Keep only highest score for each disease
        if (
            disease not in best_detections
            or score_value > best_detections[disease]
        ):
            best_detections[disease] = score_value


    # --------------------------------------------------
    # Display Diseases
    # --------------------------------------------------

    st.divider()

    st.subheader("🔎 Detected Diseases")


    if best_detections:

        detected = sorted(
            best_detections.items(),
            key=lambda x: x[1],
            reverse=True
        )

        for disease, score in detected:

            col1, col2 = st.columns([4, 1])

            with col1:

                st.write(
                    f"🌱 **{disease}**"
                )

            with col2:

                st.write(
                    f"**{score:.1%}**"
                )

            st.progress(
                min(score, 1.0)
            )

    else:

        st.info(
            "No disease detected above the selected "
            "confidence threshold."
        )


else:

    # --------------------------------------------------
    # Initial State
    # --------------------------------------------------

    st.info(
        "👆 Upload a plant image to start disease detection."
    )