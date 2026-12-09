import base64
import json
import os
import urllib.error
import urllib.request
import streamlit as st

st.set_page_config(
    page_title="Escáner de Medicamentos",
    page_icon="💊",
    layout="centered",
)

st.markdown(
    """
    <style>
        .header-box {
            background: linear-gradient(135deg, #0f766e 0%, #134e4a 100%);
            color: #ffffff;
            padding: 1.5rem 1.75rem;
            border-radius: 16px;
            margin-bottom: 1.25rem;
        }
        .header-box h1 {
            color: #ffffff !important;
            margin: 0 0 0.3rem 0;
            font-size: 1.8rem;
        }
        .header-box p {
            color: #ccfbf1;
            margin: 0;
        }
        .result-box {
            background-color: #ffffff;
            border: 1px solid #cbd5e1;
            border-left: 6px solid #0d9488;
            border-radius: 14px;
            padding: 1.3rem 1.5rem;
            margin-top: 1rem;
        }
        .warning-box {
            background-color: #fffbeb;
            border: 1px solid #fde68a;
            color: #92400e;
            padding: 0.85rem 1rem;
            border-radius: 10px;
            font-size: 0.9rem;
            margin-top: 1rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def obtener_api_key() -> str:
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return str(st.secrets["GEMINI_API_KEY"]).strip()
    except Exception:
        pass
    return os.environ.get("GEMINI_API_KEY", "").strip()


def analizar_medicamento(image_bytes: bytes, mime_type: str, api_key: str, model_id: str) -> dict:
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model_id}:generateContent?key={api_key}"
    )
    b64_img = base64.b64encode(image_bytes).decode("utf-8")

    prompt = (
        "Analiza la imagen de este medicamento y responde ÚNICAMENTE con un JSON válido "
        "(sin markdown ``` ni texto adicional) con estas claves exactas:\n"
        "{\n"
        '  "nombre": "Nombre comercial o del producto visible",\n'
        '  "principio_activo": "Sustancia activa y concentración",\n'
        '  "uso": "Para qué se usa comúnmente y de qué forma",\n'
        '  "precauciones": "Precauciones o advertencias generales importantes"\n'
        "}"
    )

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": mime_type, "data": b64_img}},
                ]
            }
        ],
        "generationConfig": {"temperature": 0.2},
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    raw_text = (
        data.get("candidates", [{}])[0]
        .get("content", {})
        .get("parts", [{}])[0]
        .get("text", "")
        .strip()
    )

    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")
        if raw_text.lower().startswith("json"):
            raw_text = raw_text[4:].strip()

    return json.loads(raw_text)


with st.sidebar:
    st.header("API")
    clave_guardada = obtener_api_key()
    api_key = st.text_input(
        "GEMINI_API_KEY",
        value=clave_guardada,
        type="password",
    ).strip()
    model_id = st.text_input("Modelo Gemini", value="gemini-3.8-flash").strip() or "gemini-3.8-flash"

st.markdown(
    """
    <div class="header-box">
        <h1>💊 Escáner de Medicamentos</h1>
        <p>Sube o toma una foto del medicamento para ver su nombre, sustancia activa y uso.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

fuente = st.radio("Origen de la imagen", ["Subir foto", "Cámara"], horizontal=True)

if fuente == "Subir foto":
    archivo = st.file_uploader("Elige una imagen", type=["jpg", "jpeg", "png", "webp"])
else:
    archivo = st.camera_input("Toma una foto del medicamento")

if st.button("Analizar", type="primary", use_container_width=True):
    if archivo is None:
        st.warning("Sube o toma una foto primero.")
    elif not api_key:
        st.error(
            'Configura tu clave en **Advanced settings → Secrets** de Streamlit como `GEMINI_API_KEY = "tu_clave"` '
            "o escríbela en la barra lateral."
        )
    else:
        with st.spinner("Analizando imagen..."):
            try:
                resultado = analizar_medicamento(
                    image_bytes=archivo.getvalue(),
                    mime_type=archivo.type or "image/jpeg",
                    api_key=api_key,
                    model_id=model_id,
                )
                st.markdown(
                    f"""
                    <div class="result-box">
                        <h3>{resultado.get("nombre", "Medicamento")}</h3>
                        <p><strong>Principio activo:</strong> {resultado.get("principio_activo", "No visible")}</p>
                        <p><strong>Uso:</strong> {resultado.get("uso", "No disponible")}</p>
                        <p><strong>Precauciones:</strong> {resultado.get("precauciones", "Consultar prospecto o médico")}</p>
                    </div>
                    <div class="warning-box">
                        Información orientativa basada en la imagen; consulta siempre a un médico o farmacéutico.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            except urllib.error.HTTPError as e:
                st.error(f"Error de API ({e.code}). Revisa tu `GEMINI_API_KEY` o el nombre del modelo.")
            except json.JSONDecodeError:
                st.error("No se pudo interpretar la respuesta de la IA. Intenta con otra foto más clara.")
