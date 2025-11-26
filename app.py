import streamlit as st
import cv2
import tempfile
from ultralytics import YOLO
from utils.draw import draw_boxes
from detection.detector import HelmetDetector, VehicleDetector

st.set_page_config(page_title="Traffic AI System", layout="wide")
st.title("🚦 Traffic AI Analysis System (Demo)")

# ---- Load models ----
@st.cache_resource
def load_models():
    helmet_model = None
    vehicle_model = None
    try:
        helmet_model = HelmetDetector()
    except Exception as e:
        st.error("HelmetDetector error: " + str(e))

    try:
        vehicle_model = VehicleDetector()
    except Exception as e:
        st.error("VehicleDetector error: " + str(e))

    return helmet_model, vehicle_model

helmet_model, vehicle_model = load_models()

# ---- Sidebar ----
st.sidebar.header("Settings")
conf = st.sidebar.slider("Detection confidence", 0.1, 0.9, 0.25)

# ---- Image Upload ----
uploaded = st.file_uploader("Upload an image (jpg, png)", type=["jpg", "jpeg", "png"])
if uploaded:
    tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".jpg")
    tmp_file.write(uploaded.getbuffer())
    tmp_file.flush()
    frame = cv2.imread(tmp_file.name)

    if frame is not None:
        vehicles = []
        helmets = []

        if vehicle_model:
            try:
                result = vehicle_model.detect(frame, conf=conf)
                vehicles = result
            except Exception as e:
                st.error("Vehicle detection error: " + str(e))

        if helmet_model:
            try:
                result = helmet_model.detect(frame, conf=conf)
                helmets = result
            except Exception as e:
                st.warning("Helmet detection error: " + str(e))

        plates = []  # Optional

        out_img = draw_boxes(frame, vehicles=vehicles, helmets=helmets, plates=plates)
        st.image(out_img, use_column_width=True, caption="Processed Image")

        st.subheader("Results")
        st.write(f"Vehicles detected: {len(vehicles)}")
        st.write(f"Helmets detected: {len(helmets)}")
        st.write(f"Plates detected: {len(plates)}")
    else:
        st.error("Failed to read uploaded image.")
else:
    st.info("Upload an image to run detection.")
