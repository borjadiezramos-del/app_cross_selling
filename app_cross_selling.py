import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import logging

# Configurar logger
logger = logging.getLogger(__name__)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s %(levelname)s %(name)s: %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)
logger.setLevel(logging.INFO)

# Funciones de saneamiento para export CSV (prevenir CSV/Excel injection)
def sanitize_csv_field(s):
    # Previene inyección en Excel/CSV neutralizando líderes =, +, -, @
    if isinstance(s, str) and s and s[0] in ('=', '+', '-', '@'):
        return "'" + s
    return s

def sanitize_dataframe_for_csv(df):
    # Aplicar saneamiento solo a columnas de tipo object/string
    for col in df.select_dtypes(include=['object']).columns:
        df[col] = df[col].apply(sanitize_csv_field)
    return df

# Configuración de página de Streamlit
st.set_page_config(
    page_title="Ges Seguros - Motor de Propensión GesHogar",
    page_icon="🏠",
    layout="wide"
)

# Estilos personalizados para mantener la estética corporativa (Azul Ges)
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    h1 {
        color: #1E3A8A;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    h3 {
        color: #2F5496;
    }
    .stButton>button {
        background-color: #1E3A8A;
        color: white;
        border-radius: 5px;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🏠 Ges Seguros: Motor Bayesiano de Venta Cruzada (GesHogar)")
st.write("""
Este cuadro de mando interactivo permite cargar la cartera de clientes de **Ges Seguros** para evaluar la 
probabilidad de propensión de compra del seguro de hogar (**GesHogar**) mediante una **Red Bayesiana 100% explicable** (sin caja negra).
""")

# Barra lateral para parámetros actuariales
st.sidebar.header("⚙️ Parámetros de la Red Bayesiana")
st.sidebar.write("Defina las probabilidades actuariales a priori y la Tabla de Probabilidad Condicional (CPT):")

# Inputs de probabilidades a priori
st.sidebar.subheader("Probabilidades a Priori (Base)")
p_c_input = st.sidebar.slider("P(Comunidad_Asegurada = Sí)", 0.0, 1.0, 0.06, 0.01)
p_a_input = st.sidebar.slider("P(Asistencia_Grúa = Sí)", 0.0, 1.0, 0.60, 0.01)
p_s_input = st.sidebar.slider("P(Satisfacción_Siniestro = Alta)", 0.0, 1.0, 0.44, 0.01)

# CPT de GesHogar
st.sidebar.subheader("CPT: P(GesHogar = Sí | C, A, S)")
cpt_000 = st.sidebar.slider("P(H=1 | C=0, A=0, S=0) [Cliente Neutro]", 0.0, 1.0, 0.10)
cpt_001 = st.sidebar.slider("P(H=1 | C=0, A=0, S=1) [Solo Satisfecho]", 0.0, 1.0, 0.30)
cpt_010 = st.sidebar.slider("P(H=1 | C=0, A=1, S=0) [Solo Previsor/Grúa]", 0.0, 1.0, 0.25)
cpt_011 = st.sidebar.slider("P(H=1 | C=0, A=1, S=1) [Previsor + Satisfecho]", 0.0, 1.0, 0.50)
cpt_100 = st.sidebar.slider("P(H=1 | C=1, A=0, S=0) [Solo Descuento Comunidad]", 0.0, 1.0, 0.40)
cpt_101 = st.sidebar.slider("P(H=1 | C=1, A=0, S=1) [Descuento + Satisfecho]", 0.0, 1.0, 0.70)
cpt_110 = st.sidebar.slider("P(H=1 | C=1, A=1, S=0) [Descuento + Previsor]", 0.0, 1.0, 0.65)
cpt_111 = st.sidebar.slider("P(H=1 | C=1, A=1, S=1) [Perfil Perfecto]", 0.0, 1.0, 0.95)

# CPT mapeada para el motor de inferencia
cpt_h = {
    (0, 0, 0): cpt_000, (0, 0, 1): cpt_001, (0, 1, 0): cpt_010, (0, 1, 1): cpt_011,
    (1, 0, 0): cpt_100, (1, 0, 1): cpt_101, (1, 1, 0): cpt_110, (1, 1, 1): cpt_111
}

# Subir archivo Excel
uploaded_file = st.file_uploader("📂 Sube aquí el archivo Excel con tu cartera de clientes (ej. cartera_sintetica_ges_seguros_v2.xlsx)", type=["xlsx"])

if uploaded_file is not None:
    try:
        # Cargar el Excel
        df = pd.read_excel(uploaded_file, sheet_name="Cartera_Clientes_Completa")
        st.success("¡Archivo cargado correctamente!")
        
        # Validar columnas mínimas necesarias
        required_cols = ['ID_Cliente', 'Nombre', 'GesComunidades_Activo', 'Llamadas_Grua_1Anio', 'CSAT_Siniestro_Reciente']
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            st.error(f"Faltan las siguientes columnas necesarias en el archivo: {missing_cols}")
        else:
            # Preprocesar variables temporales para la inferencia
            df['C'] = df['GesComunidades_Activo'].fillna(0).astype(int)
            df['A'] = (df['Llamadas_Grua_1Anio'] >= 1).astype(int)
            # Normalizar satisfacción (CSAT >= 4 es Alta, <= 3 es Baja, NaN es no observado)
            df['S'] = df['CSAT_Siniestro_Reciente'].apply(lambda x: 1.0 if x >= 4 else (0.0 if x <= 3 else np.nan))
            
            # Distribuciones para la red
            p_c = {1: p_c_input, 0: 1.0 - p_c_input}
            p_a = {1: p_a_input, 0: 1.0 - p_a_input}
            p_s = {1: p_s_input, 0: 1.0 - p_s_input}
            
            # Motor de Inferencia por Enumeración y Marginalización
            def infer_propensity(row):
                c_val = int(row['C'])
                a_val = int(row['A'])
                s_val = row['S']
                
                prob_h = {}
                for h_val in [0, 1]:
                    joint_sum = 0.0
                    if not pd.isna(s_val):  # Caso observado
                        s_int = int(s_val)
                        p_h_given_cas = cpt_h[(c_val, a_val, s_int)] if h_val == 1 else (1.0 - cpt_h[(c_val, a_val, s_int)])
                        joint_sum = p_c[c_val] * p_a[a_val] * p_s[s_int] * p_h_given_cas
                    else:  # Caso oculto / Marginalización
                        for s_temp in [0, 1]:
                            p_h_given_cas = cpt_h[(c_val, a_val, s_temp)] if h_val == 1 else (1.0 - cpt_h[(c_val, a_val, s_temp)])
                            joint_sum += p_c[c_val] * p_a[a_val] * p_s[s_temp] * p_h_given_cas
                    prob_h[h_val] = joint_sum
                
                total = prob_h[0] + prob_h[1]
                return prob_h[1] / total if total > 0 else 0.0

            # Aplicar motor bayesiano
            with st.spinner("Ejecutando inferencia bayesiana en tiempo real..."):
                df['Probabilidad_Hogar'] = df.apply(infer_propensity, axis=1)
                
            st.subheader("🎯 Resultados de la Inferencia de Cartera")
            
            # Métricas rápidas
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Clientes Analizados", len(df))
            with col2:
                alta_prop = len(df[df['Probabilidad_Hogar'] >= 0.65])
                st.metric("Clientes con Propensión Alta (>= 65%)", alta_prop)
            with col3:
                comunidad_descuento = len(df[df['C'] == 1])
                st.metric("Clientes elegibles para Descuento Comunidad (25%)", comunidad_descuento)
                
            # Control de visualización interactivo
            st.write("---")
            st.subheader("👥 Lista de Clientes Priorizados para la Campaña")
            top_n = st.slider("Seleccionar número de clientes a mostrar en la tabla de prioridad:", 5, 200, 50)
            
            # Filtrar y ordenar la tabla final para el equipo de marketing
            df_display = df[[
                'ID_Cliente', 'Nombre', 'Edad', 'Ciudad_Municipio', 'Provincia', 
                'GesComunidades_Activo', 'Llamadas_Grua_1Anio', 'CSAT_Siniestro_Reciente', 'Probabilidad_Hogar'
            ]].sort_values(by='Probabilidad_Hogar', ascending=False).head(top_n)
            
            # Formatear probabilidad como porcentaje visible
            df_display['Probabilidad_Hogar'] = df_display['Probabilidad_Hogar'].apply(lambda x: f"{x:.2%}")
            
            # Mostrar la tabla interactiva
            st.dataframe(df_display, use_container_width=True)
            
            # Botón de descarga (sanitizamos para evitar inyección en Excel)
            df_export = df.sort_values(by='Probabilidad_Hogar', ascending=False).copy()
            df_export = sanitize_dataframe_for_csv(df_export)
            csv = df_export.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Descargar Cartera Completa Puntuada en CSV",
                data=csv,
                file_name="campana_priorizada_geshogar.csv",
                mime="text/csv"
            )
            
            # Visualización gráfica de la distribución de propensiones
            st.write("---")
            st.subheader("📊 Distribución de Probabilidades de la Cartera")
            
            fig, ax = plt.subplots(figsize=(10, 4))
            ax.hist(df['Probabilidad_Hogar'], bins=20, color='#2F5496', edgecolor='white', alpha=0.9)
            ax.set_title("Número de Clientes según su Probabilidad de Propensión a GesHogar", fontsize=12, color='#1E3A8A', fontweight='bold')
            ax.set_xlabel("Probabilidad de Propensión (0.0 a 1.0)")
            ax.set_ylabel("Cantidad de Clientes")
            ax.grid(axis='y', linestyle='--', alpha=0.7)
            
            st.pyplot(fig)
            
    except Exception as e:
        logger.exception("Ocurrió un error al procesar el archivo de cartera")
        st.error("Se produjo un error al procesar el archivo. Contacte con el administrador.")
else:
    st.info("A la espera de que subas un archivo Excel para iniciar el motor de recomendación.")
