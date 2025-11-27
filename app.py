import streamlit as st
import torch
import torch.nn as nn
import torchvision.transforms as T
from PIL import Image
from datetime import datetime
import json, os
from pathlib import Path
from db_utils import *
import config as cfg
import timm

# ---------------- INITIAL SETUP ----------------
init_db()
Path(cfg.UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)
Path("models").mkdir(parents=True, exist_ok=True)

# ---------------- MODEL LOADING ----------------
@st.cache_resource
def load_model():
    """Load EfficientNetV2 model trained for binary classification."""
    model_name = "tf_efficientnetv2_b1"
    model = timm.create_model(model_name, pretrained=False, num_classes=1)

    checkpoint_path = cfg.MODEL_PATH
    checkpoint = torch.load(checkpoint_path, map_location=torch.device("cpu"))
    model.load_state_dict(checkpoint, strict=False)
    model.eval()
    return model

# Load model once
model = load_model()

# Transform (match training preprocessing)
transform = T.Compose([
    T.Resize((224, 224)),
    T.ToTensor(),
    T.Normalize([0.485, 0.456, 0.406],
                [0.229, 0.224, 0.225])
])

# ---------------- SESSION MANAGEMENT ----------------
if "user" not in st.session_state:
    st.session_state["user"] = None
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
if "page" not in st.session_state:
    st.session_state["page"] = "home"

def set_session(u):
    st.session_state["user"] = u
    st.session_state["logged_in"] = True

def clear_session():
    st.session_state["user"] = None
    st.session_state["logged_in"] = False

def save_uploaded_file(f, uid):
    folder = Path(cfg.UPLOAD_FOLDER) / str(uid)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f.name
    open(path, "wb").write(f.getbuffer())
    return str(path)

# ---------------- INFERENCE FUNCTION ----------------
def run_inference(paths):
    if not paths:
        return "No images uploaded"

    out = []
    sigmoid = nn.Sigmoid()
    for p in paths:
        try:
            img = Image.open(p).convert("RGB")
            x = transform(img).unsqueeze(0)
            with torch.no_grad():
                y = model(x)
                prob = sigmoid(y).item()

            cls = 1 if prob >= 0.5 else 0
            out.append(f"{Path(p).name}: class={cls} (prob={prob:.3f})")

        except Exception as e:
            out.append(f"{Path(p).name}: Error - {e}")

    return "\n".join(out)

# ---------------- PAGES ----------------
def home():
    st.title("🧠 SLE Health Assistant")
    c1, c2 = st.columns(2)
    if c1.button("Sign Up"):
        st.session_state["page"] = "signup"
    if c2.button("Login"):
        st.session_state["page"] = "login"

def signup():
    st.header("📝 Create a New Account")
    with st.form("signup_form"):
        name = st.text_input("Full Name")
        email = st.text_input("Email")
        username = st.text_input("Username")
        role = st.selectbox("Role", ["patient", "doctor"])
        pw1 = st.text_input("Password", type="password")
        pw2 = st.text_input("Confirm Password", type="password")
        submit = st.form_submit_button("Register")

    if submit:
        if pw1 != pw2:
            st.error("❌ Passwords do not match")
            return
        try:
            create_user(name, email, username, pw1, role)
            st.success("✅ Account created successfully! Please login.")
            st.session_state["page"] = "login"
        except Exception as ex:
            st.error(f"Error: {ex}")

    # Back Button
    if st.button("🔙 Back to Home"):
        st.session_state["page"] = "home"
        st.experimental_rerun()

def login():
    st.header("🔐 Login to Your Account")
    with st.form("login_form"):
        iden = st.text_input("Username or Email")
        pw = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")

    if submit:
        user = check_user_credentials(iden, pw)
        if user:
            user.pop("password_hash", None)
            set_session(user)
            st.session_state["page"] = "dashboard"
        else:
            st.error("❌ Invalid credentials")

    # Back Button
    if st.button("🔙 Back to Home"):
        st.session_state["page"] = "home"
        st.experimental_rerun()

def patient_dashboard(user):
    st.header(f"👤 Patient Dashboard — {user['name']}")
    with st.form("report_form"):
        desc = st.text_area("Describe your symptoms")
        files = st.file_uploader("Upload skin images", accept_multiple_files=True)
        submit = st.form_submit_button("Submit & Analyze")

    if submit:
        if not files:
            st.warning("Please upload at least one image.")
            return
        paths = [save_uploaded_file(f, user['id']) for f in files]
        ai_result = run_inference(paths)
        add_medical_record(user['id'], desc, files_json=paths, ai_output=ai_result)
        st.success("✅ Record submitted successfully!")
        st.text_area("AI Output", ai_result, key="ai_output_current")

    recs = get_medical_records_for_patient(user['id'])
    st.subheader("📋 Previous Medical Records")

    if not recs:
        st.info("No previous records found.")
    else:
        for i, r in enumerate(recs):
            with st.expander(f"🗓 {r['created_at']} — {r['description'][:50]}..."):
                st.text_area(
                    "AI Output",
                    r["ai_output"],
                    key=f"ai_output_prev_{i}",
                    height=150
                )

    pres = get_prescriptions_for_patient(user['id'])
    st.subheader("💊 Prescriptions")
    for i, p in enumerate(pres):
        st.write(f"**Dr. {p['doctor_name']}** — {p['prescription_text']}")

def doctor_dashboard(user):
    st.header(f"🩺 Doctor Dashboard — Dr. {user['name']}")
    pts = get_all_patients()
    if not pts:
        st.info("No patients registered yet.")
        return

    patient_map = {f"{p['id']} - {p['name']}": p for p in pts}
    selected = st.selectbox("Select Patient", list(patient_map.keys()))
    patient = patient_map[selected]

    recs = get_medical_records_for_patient(patient['id'])
    st.subheader("📄 Patient Medical Records")

    if not recs:
        st.info("No records found for this patient.")
    else:
        for i, r in enumerate(recs):
            with st.expander(f"🗓 {r['created_at']} — {r['description'][:50]}..."):
                try:
                    imgs = json.loads(r["files_json"]) if isinstance(r["files_json"], str) else r["files_json"]
                    for img_path in imgs:
                        if os.path.exists(img_path):
                            st.image(img_path, caption=Path(img_path).name, width=200)
                except Exception:
                    pass
                st.text_area("AI Output", r["ai_output"], key=f"ai_output_doc_{i}", height=150)

    with st.form("prescription_form"):
        text = st.text_area("Write Prescription")
        submit = st.form_submit_button("Save Prescription")

    if submit:
        add_prescription(patient['id'], user['id'], text)
        st.success("✅ Prescription saved successfully!")

# ---------------- MAIN APP ----------------
def main():
    st.sidebar.title("SLE Health Assistant")

    if st.session_state["logged_in"]:
        user = st.session_state["user"]
        st.sidebar.write(f"{user['name']} ({user['role']})")
        if st.sidebar.button("Logout"):
            clear_session()
            st.session_state["page"] = "home"
            st.experimental_rerun()

    page = st.session_state["page"]

    if page == "home":
        home()
    elif page == "signup":
        signup()
    elif page == "login":
        login()
    elif page == "dashboard":
        if not st.session_state["logged_in"]:
            st.warning("Please log in first.")
            st.session_state["page"] = "login"
        else:
            user = st.session_state["user"]
            if user["role"] == "patient":
                patient_dashboard(user)
            else:
                doctor_dashboard(user)

    st.sidebar.caption("🧩 Model: EfficientNetV2 (best_model.pth)")

if __name__ == "__main__":
    main()
