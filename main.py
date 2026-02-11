import streamlit as st
import services
import database
import time

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(
    page_title="Travelers Destiny",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- ESTILOS CSS PERSONALIZADOS ---
st.markdown("""
<style>
    /* Importar Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;500;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }

    /* Color Primario: #2F275D (Índigo Profundo) */
    /* Color Secundario: #98D4EC (Azul Cielo) */

    /* Header Personalizado */
    .header-container {
        background-color: #2F275D;
        padding: 2rem;
        border-radius: 0 0 15px 15px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
    }
    
    .header-title {
        font-size: 3rem;
        font-weight: 700;
        letter-spacing: 2px;
        margin: 0;
    }
    
    .header-subtitle {
        font-size: 1.2rem;
        font-weight: 300;
        color: #98D4EC;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #2F275D;
    }
    
    section[data-testid="stSidebar"] div[class*="css"], 
    section[data-testid="stSidebar"] label, 
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] h1, h2, h3 {
        color: white !important;
    }

    /* Input Fields Styling */
    .stTextInput > div > div > input {
        border-radius: 10px;
    }

    /* Botones */
    div.stButton > button {
        background-color: #98D4EC;
        color: #2F275D;
        font-weight: bold;
        border-radius: 25px;
        border: none;
        padding: 0.5rem 2rem;
        width: 100%;
        transition: all 0.3s ease;
    }
    
    div.stButton > button:hover {
        background-color: white;
        color: #2F275D;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }

    /* Tarjetas de Resultados */
    .result-card {
        background-color: white;
        border: 2px solid #98D4EC;
        border-radius: 15px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
    }
    
    h3 {
        color: #2F275D;
    }
    
    .price-tag {
        color: #2F275D;
        font-weight: bold;
        font-size: 1.2em;
    }

</style>
""", unsafe_allow_html=True)

# --- HEADER ---
st.markdown("""
<div class="header-container">
    <h1 class="header-title">TRAVELERS DESTINY</h1>
    <p class="header-subtitle">Diseña tu viaje soñado con Inteligencia Artificial</p>
</div>
""", unsafe_allow_html=True)

# --- SIDEBAR: INPUTS ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/201/201623.png", width=80) # Icono genérico de viaje
    st.title("Configura tu Viaje")
    
    cliente_nombre = st.text_input("Tu Nombre")
    cliente_email = st.text_input("Tu Email")
    
    st.divider()
    
    origen = st.text_input("Origen (Ciudad)", "Madrid")
    destino = st.text_input("Destino (Ciudad)", "París")
    fecha = st.date_input("Fecha de Salida")
    presupuesto = st.selectbox("Presupuesto", ["Económico", "Moderado", "Lujo", "Sin Límite"])
    adultos = st.number_input("Adultos", min_value=1, value=2)
    
    st.divider()
    
    btn_generar = st.button("✨ GENERAR COTIZACIÓN ✨")

# --- LÓGICA PRINCIPAL ---
if btn_generar:
    if not cliente_nombre or not cliente_email:
        st.warning("⚠️ Por favor, introduce tu nombre y email para continuar.")
    else:
        # Spinner personalizado
        with st.spinner('🛰️ Conectando con satélites de Travelers Destiny... Buscando las mejores ofertas.'):
            
            # 1. Buscar Datos en Amadeus
            datos_reales = services.buscar_datos_reales(origen, destino, fecha, adultos)
            
            # 2. Generar Itinerario con IA
            datos_usuario = {
                "origen": origen,
                "destino": destino,
                "fecha": str(fecha),
                "presupuesto": presupuesto,
                "adultos": adultos
            }
            itinerario = services.generar_itinerario_ia(datos_usuario, datos_reales)
            
            # Simular un poco de "thinking time" para que se aprecie la UI si responde muy rápido
            time.sleep(1)

        if itinerario:
            st.success("¡Tu viaje ha sido diseñado con éxito!")
            
            # Guardar en BD en segundo plano (simulado aqui, en prod usar threads o queues si es lento)
            services.database.guardar_cotizacion(cliente_nombre, cliente_email, destino, itinerario)

            # --- MOSTRAR RESULTADOS ---
            
            # Fila Superior: Resumen y Total
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"""
                <div class="result-card">
                    <h3>🗺️ Resumen del Viaje</h3>
                    <p>{itinerario.get('resumen', 'No disponible')}</p>
                </div>
                """, unsafe_allow_html=True)
                
            with col2:
                st.markdown(f"""
                <div class="result-card" style="text-align: center; background-color: #F0F8FF;">
                    <h3>💰 Estimación Total</h3>
                    <p class="price-tag">{itinerario.get('total_estimado', 'N/A')}</p>
                    <small>Para {adultos} adultos</small>
                </div>
                """, unsafe_allow_html=True)

            # Itinerario día a día
            st.markdown("### 📅 Itinerario Día a Día")
            for dia in itinerario.get('itinerario_dias', []):
                with st.container():
                    st.markdown(f"""
                    <div class="result-card">
                        <h4>Día {dia.get('dia')}: {dia.get('titulo')}</h4>
                        <p>{dia.get('actividad')}</p>
                    </div>
                    """, unsafe_allow_html=True)
            
            # Opciones de Vuelos y Hoteles
            col_vuelos, col_hoteles = st.columns(2)
            
            with col_vuelos:
                st.markdown("### ✈️ Vuelos Seleccionados")
                for vuelo in itinerario.get('vuelos_seleccionados', []):
                    st.markdown(f"""
                    <div class="result-card">
                        <b>{vuelo.get('aerolinea')}</b><br>
                        Trayecto: {vuelo.get('trayecto')}<br>
                        <span class="price-tag">{vuelo.get('precio')}</span>
                    </div>
                    """, unsafe_allow_html=True)
                    
            with col_hoteles:
                st.markdown("### 🏨 Sugerencias de Alojamiento")
                for hotel in itinerario.get('sugerencias_hoteles', []):
                    st.markdown(f"""
                    <div class="result-card">
                        <b>{hotel.get('nombre')}</b><br>
                        {hotel.get('descripcion')}<br>
                        <span class="price-tag">Est: {hotel.get('precio_estimado')}</span>
                    </div>
                    """, unsafe_allow_html=True)

        else:
            st.error("Hubo un error generando tu cotización. Por favor intenta de nuevo.")
