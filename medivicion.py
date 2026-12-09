import unicodedata
import streamlit as st

st.set_page_config(
    page_title="Escáner de Medicamentos",
    page_icon="💊",
    layout="centered",
)

st.markdown(
    """
    <style>
        .hero {
            background: linear-gradient(135deg, #0f766e 0%, #134e4a 100%);
            color: #ffffff;
            padding: 1.5rem 1.75rem;
            border-radius: 16px;
            margin-bottom: 1.25rem;
        }
        .hero h1 {
            color: #ffffff !important;
            margin: 0 0 0.3rem 0;
            font-size: 1.85rem;
        }
        .hero p {
            color: #ccfbf1;
            margin: 0;
        }
        .med-card {
            background-color: #ffffff;
            border: 1px solid #cbd5e1;
            border-left: 6px solid #0d9488;
            border-radius: 14px;
            padding: 1.3rem 1.5rem;
            margin-top: 1rem;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
        }
        .med-card h3 {
            margin-top: 0;
            color: #0f172a;
        }
        .badge {
            display: inline-block;
            background-color: #ccfbf1;
            color: #115e59;
            font-weight: 600;
            font-size: 0.85rem;
            padding: 0.25rem 0.65rem;
            border-radius: 999px;
            margin-bottom: 0.75rem;
        }
        .aviso {
            background-color: #fffbeb;
            border: 1px solid #fde68a;
            color: #92400e;
            padding: 0.85rem 1rem;
            border-radius: 10px;
            font-size: 0.9rem;
            margin-top: 0.9rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

MEDICAMENTOS = {
    "paracetamol": {
        "nombre": "Paracetamol (Acetaminofén)",
        "categoria": "Analgésico y antipirético",
        "uso": "Alivia el dolor leve a moderado (dolor de cabeza, dental, muscular, garganta o menstrual) y reduce la fiebre.",
        "toma": "Vía oral con agua, con o sin alimentos, respetando el horario indicado en la caja o receta.",
        "precauciones": "No superar la dosis diaria máxima ni combinar con otros antigripales que ya traigan paracetamol (riesgo de daño al hígado).",
    },
    "ibuprofeno": {
        "nombre": "Ibuprofeno",
        "categoria": "Antiinflamatorio (AINE)",
        "uso": "Reduce inflamación, dolor (muscular, articular, dental, menstrual) y fiebre.",
        "toma": "Vía oral, de preferencia después de comer para evitar irritación estomacal.",
        "precauciones": "Evitar si hay gastritis, úlcera gástrica, problemas renales o embarazo sin supervisión médica.",
    },
    "naproxeno": {
        "nombre": "Naproxeno",
        "categoria": "Antiinflamatorio (AINE)",
        "uso": "Alivia dolor e inflamación en golpes, torceduras, dolor muscular, articular o cólicos menstruales.",
        "toma": "Vía oral junto con alimentos o leche.",
        "precauciones": "Puede irritar el estómago; no combinar con otros antiinflamatorios como ibuprofeno o diclofenaco.",
    },
    "diclofenaco": {
        "nombre": "Diclofenaco",
        "categoria": "Antiinflamatorio y analgésico",
        "uso": "Tratamiento de dolor e inflamación aguda (lumbalgia, contracturas, golpes o dolor articular).",
        "toma": "Vía oral con alimentos (o aplicación tópica si es gel).",
        "precauciones": "Precaución en personas con gastritis, hipertensión o problemas cardiovasculares o renales.",
    },
    "ketorolaco": {
        "nombre": "Ketorolaco",
        "categoria": "Analgésico potente (AINE)",
        "uso": "Alivio a corto plazo del dolor moderado a fuerte (por ejemplo, dolor dental o postoperatorio).",
        "toma": "Vía oral o sublingual por pocos días según indicación médica.",
        "precauciones": "No debe usarse por más de 5 días seguidos por riesgo de sangrado gástrico o daño renal.",
    },
    "loratadina": {
        "nombre": "Loratadina",
        "categoria": "Antihistamínico",
        "uso": "Alivia síntomas de alergia como estornudos, flujo nasal, picazón en nariz/garganta, ojos llorosos y urticaria.",
        "toma": "Vía oral, generalmente 1 vez al día.",
        "precauciones": "Consultar al médico si hay enfermedad del hígado; rara vez produce sueño leve.",
    },
    "cetirizina": {
        "nombre": "Cetirizina",
        "categoria": "Antihistamínico",
        "uso": "Controla rinitis alérgica, estornudos, picazón y ronchas en la piel.",
        "toma": "Vía oral con agua, una vez al día.",
        "precauciones": "Puede causar algo de somnolencia en algunas personas; evitar alcohol.",
    },
    "omeprazol": {
        "nombre": "Omeprazol",
        "categoria": "Inhibidor de ácido gástrico",
        "uso": "Reduce la producción de ácido en el estómago; se usa para gastritis, reflujo gastroesofágico y acidez.",
        "toma": "Vía oral en ayunas, unos 30 minutos antes del desayuno, tragando la cápsula entera.",
        "precauciones": "Si las molestias duran más de 2 semanas, requiere valoración médica.",
    },
    "amoxicilina": {
        "nombre": "Amoxicilina",
        "categoria": "Antibiótico (Penicilina)",
        "uso": "Combate infecciones causadas por bacterias (garganta, oído, vías respiratorias, urinarias o dentales).",
        "toma": "Vía oral completando todos los días indicados por el médico, aunque los síntomas mejoren antes.",
        "precauciones": "No sirve para gripe o virus. No tomar si eres alérgico a la penicilina. Requiere receta médica.",
    },
    "azitromicina": {
        "nombre": "Azitromicina",
        "categoria": "Antibiótico (Macrólido)",
        "uso": "Trata infecciones bacterianas respiratorias, de piel o garganta.",
        "toma": "Vía oral una vez al día por el tiempo exacto recetado.",
        "precauciones": "Requiere prescripción médica; no automedicarse para evitar resistencia bacteriana.",
    },
    "metformina": {
        "nombre": "Metformina",
        "categoria": "Antidiabético oral",
        "uso": "Ayuda a controlar los niveles de glucosa (azúcar) en sangre en personas con diabetes tipo 2.",
        "toma": "Vía oral junto con las comidas para disminuir molestias digestivas.",
        "precauciones": "Uso bajo estricto control médico; evitar consumo excesivo de alcohol.",
    },
    "losartan": {
        "nombre": "Losartán",
        "categoria": "Antihipertensivo",
        "uso": "Controla la presión arterial alta y protege la función renal en ciertos pacientes.",
        "toma": "Vía oral todos los días a la misma hora.",
        "precauciones": "No suspender de golpe sin indicación médica; contraindicado en el embarazo.",
    },
    "salbutamol": {
        "nombre": "Salbutamol",
        "categoria": "Broncodilatador",
        "uso": "Abre las vías respiratorias para aliviar dificultad para respirar, silbidos en el pecho o crisis de asma.",
        "toma": "Inhalado mediante aerosol según indicación médica.",
        "precauciones": "Si necesitas usarlo con demasiada frecuencia, acude a revisión médica urgente.",
    },
    "ambroxol": {
        "nombre": "Ambroxol",
        "categoria": "Mucolítico / Expectorante",
        "uso": "Ayuda a fluidificar las flemas y facilita expulsarlas en casos de tos con flema o bronquitis.",
        "toma": "Vía oral (jarabe o tabletas) acompañado de buena hidratación.",
        "precauciones": "No combinar con medicamentos que cortan la tos seca sin indicación médica.",
    },
    "buscapina": {
        "nombre": "Butilhioscina (Buscapina)",
        "categoria": "Antiespasmódico",
        "uso": "Alivia espasmos y cólicos abdominales, estomacales, intestinales o menstruales.",
        "toma": "Vía oral con agua cuando se presente el cólico.",
        "precauciones": "Precaución en glaucoma, retención urinaria o taquicardia.",
    },
}

ALIAS = {
    "tempra": "paracetamol",
    "tylenol": "paracetamol",
    "acetaminofen": "paracetamol",
    "advil": "ibuprofeno",
    "motrin": "ibuprofeno",
    "actron": "ibuprofeno",
    "flanax": "naproxeno",
    "voltaren": "diclofenaco",
    "cataflam": "diclofenaco",
    "dolac": "ketorolaco",
    "clarityne": "loratadina",
    "sensibit": "loratadina",
    "zyrtec": "cetirizina",
    "losec": "omeprazol",
    "genoprazol": "omeprazol",
    "amoxil": "amoxicilina",
    "augmentin": "amoxicilina",
    "glucophage": "metformina",
    "cozaar": "losartan",
    "ventolin": "salbutamol",
    "mucosolvan": "ambroxol",
    "butilhioscina": "buscapina",
}


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def buscar_medicamento(texto: str) -> dict | None:
    limpio = normalizar(texto)
    for clave, info in MEDICAMENTOS.items():
        if clave in limpio:
            return info
    for alias, clave in ALIAS.items():
        if alias in limpio:
            return MEDICAMENTOS[clave]
    return None


st.markdown(
    """
    <div class="hero">
        <h1>💊 Escáner de Medicamentos</h1>
        <p>Sube o toma la foto del medicamento o escribe su nombre para ver al instante para qué sirve.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

col1, col2 = st.columns(2)
with col1:
    foto_subida = st.file_uploader("📷 Subir foto del medicamento", type=["jpg", "jpeg", "png", "webp"])
with col2:
    foto_camara = st.camera_input("📸 O tomar foto con cámara")

imagen = foto_subida or foto_camara
if imagen is not None:
    st.image(imagen, caption="Imagen escaneada", width=260)

texto_busqueda = st.text_input(
    "Nombre del medicamento (comercial o sustancia activa)",
    placeholder="Ej. Paracetamol, Tempra, Ibuprofeno, Omeprazol, Buscapina...",
)

if st.button("🔍 Analizar medicamento", type="primary", use_container_width=True):
    consulta = texto_busqueda.strip()
    if not consulta and imagen is not None:
        consulta = getattr(imagen, "name", "")

    if not consulta and imagen is None:
        st.warning("Sube una foto o escribe el nombre del medicamento para analizarlo.")
    else:
        resultado = buscar_medicamento(consulta)
        if resultado:
            st.markdown(
                f"""
                <div class="med-card">
                    <span class="badge">{resultado["categoria"]}</span>
                    <h3>{resultado["nombre"]}</h3>
                    <p><strong>¿Para qué sirve?</strong><br>{resultado["uso"]}</p>
                    <p><strong>Forma de uso general:</strong><br>{resultado["toma"]}</p>
                    <p><strong>Precauciones:</strong><br>{resultado["precauciones"]}</p>
                </div>
                <div class="aviso">
                    Información educativa y orientativa. Consulta siempre a un médico o farmacéutico antes de medicarte.
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.info(
                "No identificamos ese nombre todavía. Escribe el nombre o sustancia activa en el cuadro de arriba "
                "(por ejemplo: Paracetamol, Ibuprofeno, Naproxeno, Loratadina, Omeprazol, Amoxicilina, Buscapina)."
            )
