# 📊 App de Venta Cruzada (Cross-Selling)

Esta aplicación interactiva de **Streamlit** utiliza un modelo predictivo basado en una **Red Bayesiana** para identificar y priorizar a los clientes con mayor propensión a contratar el seguro (Hogar), analizando conexiones ocultas en sus pólizas actuales.

El modelo está diseñado para ser **100% transparente y explicable**, evitando el efecto "caja negra" al basarse en reglas de negocio actuariales claras y auditables.

## 🛠️ Características de la Aplicación

*   **Carga de datos interactiva**: Permite subir cualquier archivo Excel de la cartera de clientes de forma segura.
*   **Ajustes actuariales en tiempo real**: Deslizadores gráficos para modificar probabilidades a priori y la Tabla de Probabilidad Condicional (CPT).
*   **Priorización inteligente**: Muestra el listado de clientes ordenado por probabilidad de conversión y permite definir el tamaño de la muestra comercial.
*   **Análisis visual**: Gráficos de distribución de probabilidad para evaluar el alcance de la campaña.
*   **Exportación rápida**: Botón para descargar el listado de leads prioritarios en formato CSV listo para el CRM.

## 📂 Estructura del Proyecto

*   `app_cross_selling.py`: Código principal de la aplicación web en Streamlit.
*   `requirements.txt`: Archivo con las librerías de Python necesarias para el despliegue.
*   `cartera_sintetica_ges_seguros_v3.xlsx`: Base de datos de prueba con 1.000 clientes puntuados.
*   `manual_usuario_bayes.pdf`: Guía técnica y argumentario de venta comercial para los agentes de seguros.

## 🚀 Instalación y Ejecución Local

Si deseas ejecutar la aplicación en tu propio ordenador, sigue estos pasos:

1. Clona este repositorio o descarga los archivos.
2. Instala las dependencias necesarias:
   ```bash
   pip install -r requirements.txt
Lanza la aplicación en tu navegador local:
🔒 Privacidad y RGPD
La aplicación procesa los datos cargados en la memoria del navegador en tiempo real. No se almacena información de los clientes ni de los archivos Excel en servidores externos, garantizando el pleno cumplimiento de las normativas de protección de datos.
