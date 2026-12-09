import streamlit as st

# 1. Configuración general de la página
st.set_page_config(
    page_title="Mi App en Streamlit",
    page_icon="✨",
    layout="wide",
)

# 2. Estilos CSS personalizados para tarjetas y encabezado
st.markdown(
    """
    <style>
        .hero-card {
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            color: #f8fafc;
            padding: 1.75rem 2rem;
            border-radius: 16px;
            margin-bottom: 1.5rem;
            border: 1px solid rgba(148, 163, 184, 0.2);
        }
        .hero-card h1 {
            color: #ffffff;
            margin: 0 0 0.4rem 0;
            font-size: 2rem;
        }
        .hero-card p {
            color: #cbd5e1;
            margin: 0;
            font-size: 1rem;
        }
        .info-box {
            background-color: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 1.25rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# 3. Barra lateral (sidebar)
with st.sidebar:
    st.header("Panel de control")
    nombre = st.text_input("Tu nombre", placeholder="Escribe aquí...")
    seccion = st.selectbox("Sección activa", ["Inicio", "Datos", "Configuración"])
    st.divider()
    st.caption("Subido desde GitHub a Streamlit")

# 4. Encabezado principal
saludo = f"¡Hola, {nombre}!" if nombre else "¡Bienvenido a tu app!"
st.markdown(
    f"""
    <div class="hero-card">
        <h1>{saludo}</h1>
        <p>Estás viendo la sección: <strong>{seccion}</strong>. Personaliza este espacio con tu contenido.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# 5. Columnas y métricas de ejemplo
col1, col2, col3 = st.columns(3)
col1.metric("Estado", "Activo", "+100%")
col2.metric("Visitas hoy", "24", "+12%")
col3.metric("Versión", "v1.0", "Estable")

st.markdown("---")

# 6. Área de trabajo principal
st.subheader("Contenido principal")
st.write("Aquí puedes colocar tus tablas, gráficos, formularios o textos de tu proyecto.")

with st.expander("Ver ejemplo de caja de información"):
    st.info("Guarda este archivo como `app.py`, súbelo a la rama `main` en GitHub y Streamlit actualizará la app automáticamente.")
