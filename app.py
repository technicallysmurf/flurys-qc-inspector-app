import base64
import io
import json
import os
from datetime import datetime

import pandas as pd
import requests
import streamlit as st
from PIL import Image


PRODUCTS = {
    "Chocolate Cube": {
        "target": 90,
        "weight_g": 90,
        "color": "#4A2A1D",
        "shape": "SQUARE",
        "parameters": [
            {
                "name": "Shape Accuracy",
                "weight": 25,
                "ideal": "Uniform cube shape, straight sides, equal height on every face, no collapsing or leaning.",
            },
            {
                "name": "Colour Uniformity",
                "weight": 20,
                "ideal": "Deep, consistent chocolate brown all over with no dry or faded patches.",
            },
            {
                "name": "Decoration Accuracy",
                "weight": 15,
                "ideal": "White chocolate treble-clef centred on top, proper thickness, fully intact with no breaks.",
            },
            {
                "name": "Coating Consistency",
                "weight": 20,
                "ideal": "Even chocolate crumb coating on every side, no bald or thin patches.",
            },
            {
                "name": "Surface Gloss",
                "weight": 20,
                "ideal": "Smooth, glossy ganache top with no cracks or dull/matte spots.",
            },
        ],
    },
    "Rum Ball": {
        "target": 90,
        "weight_g": 90,
        "color": "#3B2418",
        "shape": "CIRCLE",
        "parameters": [
            {
                "name": "Shape Consistency",
                "weight": 30,
                "ideal": "Uniform spherical shape, consistent diameter, well-proportioned and round.",
            },
            {
                "name": "Coating Uniformity",
                "weight": 25,
                "ideal": "Complete, even chocolate coating with no exposed or thin areas.",
            },
            {
                "name": "Decoration Accuracy",
                "weight": 15,
                "ideal": "Consistent drizzle/decorative lines, evenly spaced, neat and precise.",
            },
            {
                "name": "Surface Finish",
                "weight": 15,
                "ideal": "Smooth surface, no cracks, no dents or uneven spots.",
            },
            {
                "name": "Colour Consistency",
                "weight": 15,
                "ideal": "Rich, even dark chocolate colour with no faded or patchy areas.",
            },
        ],
    },
    "Strawberry Cube": {
        "target": 90,
        "weight_g": 90,
        "color": "#E985A8",
        "shape": "SQUARE",
        "parameters": [
            {
                "name": "Shape Consistency",
                "weight": 25,
                "ideal": "Perfect cube shape, uniform edges, vertical sides, no collapsing or leaning.",
            },
            {
                "name": "Colour Match",
                "weight": 20,
                "ideal": "Light pink glossy top coating, uniform colour with no dark or faded patches.",
            },
            {
                "name": "Decoration Placement",
                "weight": 20,
                "ideal": "Chocolate treble-clef centred on top, correct orientation, no broken decoration.",
            },
            {
                "name": "Crumb Uniformity",
                "weight": 20,
                "ideal": "Even crumb coverage on all four sides, no exposed sponge, no excessive crumb buildup.",
            },
            {
                "name": "Surface Finish",
                "weight": 15,
                "ideal": "Smooth glaze with no air bubbles, cracks, or rough spots.",
            },
        ],
    },
    "Chocolate Boat": {
        "target": 90,
        "weight_g": 90,
        "color": "#3B2418",
        "shape": "OVAL",
        "parameters": [
            {
                "name": "Shape Accuracy",
                "weight": 25,
                "ideal": "Symmetrical oval shape, consistent curvature, uniform dimensions.",
            },
            {
                "name": "Colour Consistency",
                "weight": 20,
                "ideal": "Dark chocolate finish, consistent shade, no light or faded areas.",
            },
            {
                "name": "Decoration Pattern",
                "weight": 20,
                "ideal": "White chocolate lines evenly spaced with proper, symmetrical alignment.",
            },
            {
                "name": "Gloss Level",
                "weight": 20,
                "ideal": "High-gloss, reflective surface appearance.",
            },
            {
                "name": "Surface Defects",
                "weight": 15,
                "ideal": "No cracks, dents, scratches, or fingerprints; a clean surface.",
            },
        ],
    },
    "Lemon Tart": {
        "target": 90,
        "weight_g": 90,
        "color": "#F2C12E",
        "shape": "CIRCLE",
        "parameters": [
            {
                "name": "Shape Accuracy",
                "weight": 25,
                "ideal": "Perfect circular tart, even diameter, uniform shell thickness.",
            },
            {
                "name": "Colour Match",
                "weight": 25,
                "ideal": "Bright, uniform lemon yellow with no pale or dark patches.",
            },
            {
                "name": "Decoration Placement",
                "weight": 15,
                "ideal": "Chocolate writing centred, clean lines, intact and legible design.",
            },
            {
                "name": "Filling Smoothness",
                "weight": 20,
                "ideal": "Smooth, glossy filling with no bubbles or cracks.",
            },
            {
                "name": "Surface Finish",
                "weight": 15,
                "ideal": "Glossy, clean surface with no blemishes or burnt spots.",
            },
        ],
    },
}

CITIES = ["Mumbai", "Kolkata", "Hyderabad"]
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"


st.set_page_config(
    page_title="Flurys QC Inspector",
    page_icon="QC",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Pinyon+Script&family=Playfair+Display:wght@600;700&family=Poppins:wght@300;400;500;600;700&display=swap');
      :root {
        --ink:#3A1B2B; --maroon:#7A1F3D; --deep:#5C1530; --pink:#E85D8A;
        --blush:#FDEFF4; --line:#F0D3DF; --gold:#C9A66B;
      }
      .stApp {
        background:
          radial-gradient(900px 500px at 90% -10%, #FFF6F9 0%, transparent 60%),
          linear-gradient(180deg,#FDEFF4 0%, #FBD9E6 100%);
        color: var(--ink);
      }
      .block-container {max-width: 720px; padding: 1.3rem 1rem 3rem;}
      h1, h2, h3 {font-family: 'Playfair Display', serif; color: var(--deep);}
      div, p, label, span, button {font-family: 'Poppins', sans-serif;}
      .brand-row {display:flex; align-items:flex-end; justify-content:space-between; gap:16px; margin-bottom:8px;}
      .brand {font-family:'Pinyon Script', cursive; font-size:54px; color:var(--pink); line-height:.9;}
      .eyebrow {font-size:11px; letter-spacing:.16em; color:var(--maroon); font-weight:700; text-transform:uppercase; text-align:right;}
      .tagline {font-size:13px; color:#9C5C73; font-style:italic; margin-top:-10px; margin-bottom:18px;}
      .metric-card {
        background:#fff; border:1px solid #F4D8E2; border-radius:14px; padding:14px;
        box-shadow:0 4px 18px rgba(122,31,61,.07);
      }
      .product-pill {
        background:#fff; border:1px solid #F0D3DF; border-radius:14px; padding:12px;
        min-height:94px; box-shadow:0 3px 12px rgba(122,31,61,.055);
      }
      .shape {
        width:32px; height:32px; margin-bottom:8px; background:currentColor;
      }
      .shape.SQUARE {border-radius:6px;}
      .shape.CIRCLE {border-radius:50%;}
      .shape.OVAL {border-radius:50%; width:42px; height:26px; margin-top:3px;}
      .small-muted {font-size:12px; color:#8C5468;}
      .status-pass {color:#2E9E5B; font-weight:700;}
      .status-watch {color:#D98A1F; font-weight:700;}
      .status-fail {color:#C8394A; font-weight:700;}
      [data-testid="stMetricValue"] {color:var(--deep);}
      .stButton>button {
        border-radius:12px; border:0; background:var(--maroon); color:white; font-weight:700;
        min-height:46px;
      }
      .stDownloadButton>button {
        border-radius:12px; border:1px solid var(--maroon); color:var(--maroon); background:#fff;
      }
      @media (max-width: 520px) {
        .brand {font-size:44px;}
        .eyebrow {font-size:9px;}
        .block-container {padding-left:.75rem; padding-right:.75rem;}
      }
    </style>
    """,
    unsafe_allow_html=True,
)


def get_secret(name: str, default: str = "") -> str:
    try:
        return st.secrets.get(name, default)
    except Exception:
        return os.getenv(name, default)


def init_state() -> None:
    if "log" not in st.session_state:
        st.session_state.log = []


def header() -> None:
    st.markdown(
        """
        <div class="brand-row">
          <div class="brand">flurys</div>
          <div class="eyebrow">Quality Inspection<br><span style="color:#C9A66B;">AI-assisted SOP check</span></div>
        </div>
        <div class="tagline">For fast visual and weight checks across production units.</div>
        """,
        unsafe_allow_html=True,
    )


def product_cards() -> None:
    cols = st.columns(3)
    for idx, (name, data) in enumerate(PRODUCTS.items()):
        with cols[idx % 3]:
            st.markdown(
                f"""
                <div class="product-pill">
                  <div class="shape {data['shape']}" style="color:{data['color']}"></div>
                  <strong>{name}</strong><br>
                  <span class="small-muted">Target >= {data['target']}/100</span>
                </div>
                """,
                unsafe_allow_html=True,
            )


def resize_image_to_base64(uploaded_file, max_dim: int = 1024, quality: int = 85) -> tuple[str, Image.Image]:
    image = Image.open(uploaded_file).convert("RGB")
    image.thumbnail((max_dim, max_dim))
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=quality, optimize=True)
    return base64.b64encode(buffer.getvalue()).decode("utf-8"), image


def build_prompt(product_name: str, product: dict) -> str:
    checkpoints = "\n".join(
        f"{idx}. {item['name']} - weight {item['weight']}%. Ideal: {item['ideal']}"
        for idx, item in enumerate(product["parameters"], 1)
    )
    names = " | ".join(item["name"] for item in product["parameters"])
    return f"""You are a meticulous quality-control inspector for Flurys, a fine confectionery house.

Evaluate the attached photograph of a finished "{product_name}" against the Standard Operating Procedure below. Score strictly and only on what is visible in the photo. Do not assume, infer, or invent anything that is not visible.

SOP checkpoints:
{checkpoints}

For each checkpoint, return:
- score: integer from 0 to 100
- observation: one short, specific note mentioning visible compliance or visible defects

Then return:
- summary: one to two sentence overall verdict
- defects: short list of concrete visible defects, or an empty array

Respond with ONLY raw JSON, no markdown fences and no extra text, in exactly this shape:
{{"parameters":[{{"name":"<exact checkpoint name>","score":<0-100 integer>,"observation":"<short text>"}}],"summary":"<1-2 sentence verdict>","defects":["<defect>"]}}

The parameters array must contain exactly these {len(product["parameters"])} items, in this order, using these exact names: {names}."""


def call_anthropic(image_b64: str, prompt: str) -> dict:
    api_key = get_secret("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is missing. Add it in Streamlit Secrets before using visual inspection.")

    model = get_secret("ANTHROPIC_MODEL", "claude-sonnet-4-5")
    response = requests.post(
        ANTHROPIC_URL,
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={
            "model": model,
            "max_tokens": 1500,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/jpeg",
                                "data": image_b64,
                            },
                        },
                        {"type": "text", "text": prompt},
                    ],
                }
            ],
        },
        timeout=90,
    )
    data = response.json()
    if not response.ok:
        message = data.get("error", {}).get("message", response.text)
        raise RuntimeError(f"AI service returned an error: {message}")

    text_blocks = [block.get("text", "") for block in data.get("content", []) if block.get("type") == "text"]
    raw = "\n".join(text_blocks).strip()
    start, end = raw.find("{"), raw.rfind("}")
    if start == -1 or end == -1:
        raise RuntimeError("The AI response was not valid JSON. Try a clearer photo.")
    return json.loads(raw[start : end + 1])


def normalize_results(product: dict, parsed: dict) -> tuple[list[dict], int, str]:
    returned = parsed.get("parameters", [])
    results = []
    for spec in product["parameters"]:
        match = next((item for item in returned if item.get("name", "").strip().lower() == spec["name"].lower()), None)
        score = int(round(float(match.get("score", 0)))) if match else 0
        score = max(0, min(100, score))
        results.append(
            {
                "name": spec["name"],
                "weight": spec["weight"],
                "score": score,
                "observation": match.get("observation", "No assessment returned.") if match else "No assessment returned.",
            }
        )
    weighted = round(sum(item["score"] * item["weight"] / 100 for item in results))
    status = "pass" if weighted >= product["target"] else "watch" if weighted >= 80 else "fail"
    return results, weighted, status


def render_sop(product: dict) -> None:
    with st.expander("SOP checkpoints", expanded=False):
        for item in product["parameters"]:
            st.markdown(f"**{item['name']}** ({item['weight']}%)")
            st.caption(item["ideal"])


def render_result(product_name: str, product: dict, parsed: dict, city: str, image: Image.Image) -> None:
    results, weighted, status = normalize_results(product, parsed)
    label = {"pass": "PASS", "watch": "WATCH", "fail": "FAIL"}[status]
    css_class = {"pass": "status-pass", "watch": "status-watch", "fail": "status-fail"}[status]

    left, right = st.columns([1, 1])
    with left:
        st.metric("QC Score", f"{weighted}/100", label)
    with right:
        st.markdown(f"<div class='{css_class}' style='font-size:28px; padding-top:18px;'>{label}</div>", unsafe_allow_html=True)

    st.write(parsed.get("summary", ""))
    for item in results:
        st.progress(item["score"] / 100, text=f"{item['name']} - {item['score']}/100 - weight {item['weight']}%")
        st.caption(item["observation"])

    defects = parsed.get("defects", [])
    if defects:
        st.warning("Observed defects: " + "; ".join(defects))
    else:
        st.success("No visible defects returned by the inspection.")

    st.session_state.log.insert(
        0,
        {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "type": "Visual",
            "city": city,
            "product": product_name,
            "score": weighted,
            "status": label,
            "summary": parsed.get("summary", ""),
        },
    )


def visual_inspection() -> None:
    st.subheader("Visual inspection")
    product_name = st.selectbox("Product", list(PRODUCTS.keys()), key="visual_product")
    city = st.selectbox("Production unit", CITIES, key="visual_city")
    product = PRODUCTS[product_name]
    render_sop(product)
    uploaded = st.file_uploader("Take or upload a product photo", type=["jpg", "jpeg", "png", "webp"])

    if uploaded:
        image_b64, image = resize_image_to_base64(uploaded)
        st.image(image, caption=f"{product_name} inspection photo", use_container_width=True)
        if st.button("Run AI inspection", use_container_width=True):
            with st.spinner("Inspecting against SOP..."):
                try:
                    parsed = call_anthropic(image_b64, build_prompt(product_name, product))
                    render_result(product_name, product, parsed, city, image)
                except Exception as exc:
                    st.error(str(exc))


def weight_check() -> None:
    st.subheader("Weight check")
    product_name = st.selectbox("Product", list(PRODUCTS.keys()), key="weight_product")
    city = st.selectbox("Production unit", CITIES, key="weight_city")
    product = PRODUCTS[product_name]
    target = st.number_input("Target weight (g)", min_value=1.0, value=float(product["weight_g"]), step=1.0)
    tolerance = st.number_input("Allowed tolerance (%)", min_value=0.0, value=5.0, step=0.5)
    actual = st.number_input("Measured weight (g)", min_value=0.0, value=0.0, step=1.0)

    if st.button("Check weight", use_container_width=True):
        if actual <= 0:
            st.error("Enter a measured weight above zero.")
            return
        deviation = ((actual - target) / target) * 100
        ok = abs(deviation) <= tolerance
        st.metric("Deviation", f"{deviation:+.1f}%", "Within tolerance" if ok else "Outside tolerance")
        st.session_state.log.insert(
            0,
            {
                "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "type": "Weight",
                "city": city,
                "product": product_name,
                "score": "",
                "status": "PASS" if ok else "FAIL",
                "summary": f"Target {target:g}g, measured {actual:g}g, tolerance +/-{tolerance:g}%.",
            },
        )


def inspection_log() -> None:
    st.subheader("Inspection log")
    if not st.session_state.log:
        st.info("No entries yet in this browser session.")
        return
    data = pd.DataFrame(st.session_state.log)
    st.dataframe(data, use_container_width=True, hide_index=True)
    st.download_button(
        "Download log CSV",
        data.to_csv(index=False).encode("utf-8"),
        file_name="flurys-qc-log.csv",
        mime="text/csv",
        use_container_width=True,
    )


def main() -> None:
    init_state()
    header()
    product_cards()
    tab_visual, tab_weight, tab_log = st.tabs(["Inspect", "Weight", "Log"])
    with tab_visual:
        visual_inspection()
    with tab_weight:
        weight_check()
    with tab_log:
        inspection_log()


if __name__ == "__main__":
    main()
