import base64
import json
import os
import urllib.error
import urllib.request
import streamlit as st

# --- Configuración general ---
st.set_page_config(
    page_title="Escáner de Medicamentos",
    page_icon="💊",
    layout="wide",
)

# --- Estilos CSS ---
st.markdown(
    """
    <style>
        .main-banner {
            background: linear-gradient(135deg, #0f766e 0%, #115e59 50%, #134e4a 100%);
            color: #ffffff;
            padding: 1.8rem 2rem;
            border-radius: 18px;
            margin-bottom: 1.5rem;
            box-shadow: 0 8px 24px rgba(15, 118, 110, 0.18);
        }
        .main-banner h1 {
            color: #ffffff !important;
            margin: 0 0 0.4rem 0;
            font-size: 2rem;
        }
        .main-banner p {
            color: #ccfbf1;
            margin: 0;
            font-size: 1rem;
        }
        .med-card {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-left: 6px solid #0d9488;
            border-radius: 14px;
            padding: 1.4rem 1.6rem;
            margin-bottom: 1rem;
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
        }
        .med-title {
            font-size: 1.35rem;
            font-weight: 700;
            color: #0f172a;
            margin-bottom: 0.25rem;
        }
        .med-sub {
            color: #475569;
            font-size: 0.95rem;
            margin-bottom: 1rem;
        }
        .disclaimer-box {
            background-color: #fffbeb;
            border: 1px solid #fde68a;
            color: #92400e;
            padding: 0.9rem 1.1rem;
            border-radius: 10px;
            font-size: 0.9rem;
            margin-top: 1rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Base de ejemplo para modo prueba sin API ---
DEMO_MEDICAMENTOS = {
    "Paracetamol 500 mg": {
        "nombre_detectado": "Paracetamol 500 mg (Tabletas)",
        "principio_activo": "Paracetamol (Acetaminofén)",
        "uso_principal": "Alivio temporal del dolor leve a moderado (dolor de cabeza, muscular, dental o menstrual) y reducción de la fiebre.",
        "como_se_toma_general": "Suele tomarse por vía oral con agua, con o sin alimentos, respetando el intervalo indicado por el médico o el prospecto.",
        "precauciones": "Evitar exceder la dosis diaria máxima y no combinar con otros productos que contengan paracetamol por riesgo de daño hepático. Precaución en problemas del hígado o consumo frecuente de alcohol.",
    },
    "Ibuprofeno 400 mg": {
        "nombre_detectado": "Ibuprofeno 400 mg (Cápsulas / Grageas)",
        "principio_activo": "Ibuprofeno",
        "uso_principal": "Antiinflamatorio no esteroideo (AINE) usado para dolor, inflamación y fiebre (por ejemplo, molestias dentales, musculares o articulares).",
        "como_se_toma_general": "Generalmente se administra por vía oral, preferiblemente después de comer para reducir molestias estomacales.",
        "precauciones": "Precaución si existen antecedentes de gastritis, úlcera gástrica, problemas renales, hipertensión o embarazo. Consultar siempre con un profesional de salud.",
    },
    "Loratadina 10 mg": {
        "nombre_detectado": "Loratadina 10 mg (Tabletas)",
        "principio_activo": "Loratadina",
        "uso_principal": "Antihistamínico de segunda generación indicado para aliviar síntomas de alergia como estornudos, secreción nasal, picazón en nariz o garganta y ojos llorosos.",
        "como_se_toma_general": "Se toma por vía oral, generalmente una vez al día, antes o después de las comidas.",
        "precauciones": "Informar al médico si hay insuficiencia hepática o si se toman otros medicamentos. Aunque causa menos somnolencia que antihistamínicos antiguos, cada persona puede responder distinto.",
    },
}


def analizar_con_gemini(image_bytes: bytes, mime_type: str, api_key: str) -> dict:
    """Envía la imagen a Gemini REST API para identificar el medicamento y su uso."""
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash:generateContent?key={api_key}"
    )
    b64_img = base64.b64encode(image_bytes).decode("utf-8")

    prompt = (
        "Analiza la imagen de este medicamento (caja, frasco, blister o etiqueta). "
        "Responde ÚNICAMENTE con un objeto JSON válido (sin bloques ```json ni texto extra) "
        "con exactamente estas claves en español:\n"
        "{\n"
        '  "nombre_detectado": "Nombre comercial o presentación visible en la imagen",\n'
        '  "principio_activo": "Sustancia activa principal y concentración si se ve",\n'
        '  "uso_principal": "Para qué se usa comúnmente de forma clara y sencilla",\n'
        '  "como_se_toma_general": "Vía de administración y orientación general de uso",\n'
        '  "precauciones": "Advertencias o precauciones importantes generales"\n'
        "}\n"
        "Si la imagen no muestra un medicamento o no es legible, indícalo claramente en los campos."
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
        raw_body = json.loads(resp.read().decode("utf-8"))

    text_out = (
        raw_body.get("candidates", [{}])[0]
        .get("content", {})
        .get("parts", [{}])[0]
        .get("text", "")
        .strip()
    )

    # Limpia posibles marcas de código si el modelo las incluyó
    if text_out.startswith("```"):
        text_out = text_out.strip("`")
        if text_out.lower().startswith("json"):
            text_out = text_out[4:].strip()

    return json.loads(text_out)


def mostrar_resultado(data: dict):
    st.markdown(
        f"""
        <div class="med-card">
            <div class="med-title">💊 {data.get("nombre_detectado", "Medicamento")}</div>
            <div class="med-sub"><strong>Principio activo:</strong> {data.get("principio_activo", "No especificado")}</div>
            <p><strong>¿Para qué se usa?</strong><br>{data.get("uso_principal", "")}</p>
            <p><strong>Uso / administración general:</strong><br>{data.get("como_se_toma_general", "")}</p>
            <p><strong>Precauciones importantes:</strong><br>{data.get("precauciones", "")}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="disclaimer-box">
            <strong>Aviso:</strong> Esta aplicación ofrece información educativa y orientativa a partir del empaque;
            no sustituye la consulta médica ni la indicación de un profesional de la salud o farmacéutico.
        </div>
        """,
        unsafe_allow_html=True,
    )


# --- Barra lateral ---
with st.sidebar:
    st.header("⚙️ Configuración")
    api_key_default = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
    if not api_key_default:
        api_key_default = os.environ.get("GEMINI_API_KEY", "")

    api_key = st.text_input(
        "Gemini API Key",
        value=api_key_default,
        type="password",
        help="Pega tu clave de Google AI Studio para escanear fotos reales con IA.",
    )
    st.caption(
        "Tip: En Streamlit Community Cloud puedes guardarla en **Advanced settings → Secrets** "
        'como `GEMINI_API_KEY = "tu_clave"`.'
    )

# --- Encabezado ---
st.markdown(
    """
    <div class="main-banner">
        <h1>💊 Escáner de Medicamentos</h1>
        <p>Toma una foto o sube la imagen de un medicamento para identificarlo y conocer su uso.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Pestañas principales ---
tab1, tab2 = st.tabs(["📷 Escanear con foto", "🧪 Modo prueba sin API"])

with tab1:
    col_left, col_right = st.columns([1, 1.15], gap="large")

    with col_left:
        st.subheader("1. Captura o sube la imagen")
        metodo = st.radio(
            "Elige cómo agregar la imagen:",
            ["Usar cámara", "Subir archivo de imagen"],
            horizontal=True,
        )

        imagen_archivo = None
        if metodo == "Usar cámara":
            imagen_archivo = st.camera_input("Enfoca el nombre y presentación del medicamento")
        else:
            imagen_archivo = st.file_uploader(
                "Selecciona una foto (JPG, PNG, WEBP)",
                type=["jpg", "jpeg", "png", "webp"],
            )

        analizar_btn = st.button("🔍 Analizar medicamento", type="primary", use_container_width=True)

    with col_right:
        st.subheader("2. Resultado del escaneo")
        if analizar_btn:
            if imagen_archivo is None:
                st.warning("Primero toma una foto o sube una imagen del medicamento.")
            elif not api_key.strip():
                st.error(
                    "Falta tu **Gemini API Key**. Agrégala en la barra lateral o usa la pestaña **Modo prueba sin API**."
                )
            else:
                with st.spinner("Leyendo empaque y consultando información del medicamento..."):
                    try:
                        img_bytes = imagen_archivo.getvalue()
                        mime = imagen_archivo.type or "image/jpeg"
                        resultado = analizar_con_gemini(img_bytes, mime, api_key.strip())
                        mostrar_resultado(resultado)
                    except urllib.error.HTTPError as e:
                        st.error(f"Error al conectar con la API ({e.code}). Revisa que tu API Key sea válida.")
                    except json.JSONDecodeError:
                        st.warning("La IA respondió, pero el formato no se pudo leer. Intenta con otra foto más nítida.")
                    except Exception as e:
                        st.error(f"Ocurrió un error al analizar la imagen: {e}")
        else:
            st.info("Sube o toma una foto a la izquierda y presiona **Analizar medicamento**.")

with tab2:
    st.subheader("Prueba el diseño y la ficha de uso sin necesidad de API Key")
    seleccion = st.selectbox("Selecciona un medicamento de ejemplo:", list(DEMO_MEDICAMENTOS.keys()))
    if st.button("Mostrar ficha de ejemplo", use_container_width=False):
        mostrar_resultado(DEMO_MEDICAMENTOS[seleccion])
    else:
        mostrar_resultado(DEMO_MEDICAMENTOS[seleccion])
