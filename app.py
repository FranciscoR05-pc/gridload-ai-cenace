import joblib
import requests
from datetime import datetime
from zoneinfo import ZoneInfo
import pandas as pd
import numpy as np
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

st.set_page_config(
    page_title="GRIDLOAD // Sistema de Control de Carga Nacional",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ESTILOS GLOBALES: TIPOGRAFÍA TÉCNICA (SPACE GROTESK, INTER, JETBRAINS MONO) Y PALETA SCADA
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;600;700&family=Space+Grotesk:wght@600;700&display=swap');

:root {
    --bg-main: #0B111E;
    --bg-panel: #121B2E;
    --bg-sidebar: #0E1626;
    --border-subtle: #1E2D4A;
    --accent-cyan: #00D4FF;
    --text-primary: #F1F5F9;
    --text-muted: #94A3B8;
    --status-ok: #10B981;
    --status-crit: #EF4444;
    --status-warn: #F59E0B;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: var(--text-primary);
}

.stApp {
    background-color: var(--bg-main);
}

section[data-testid="stSidebar"] {
    background-color: var(--bg-sidebar);
    border-right: 1px solid var(--border-subtle);
}

h1, h2, h3, .title-font {
    font-family: 'Space Grotesk', sans-serif !important;
    letter-spacing: -0.02em;
}

.mono {
    font-family: 'JetBrains Mono', monospace;
}

header[data-testid="stHeader"] {
    background: transparent;
}
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

.top-header {
    border-bottom: 1px solid var(--border-subtle);
    padding-bottom: 14px;
    margin-bottom: 18px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
}
.sys-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    color: var(--accent-cyan);
    text-transform: uppercase;
    letter-spacing: 0.14em;
    margin-bottom: 4px;
}
.main-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 30px;
    font-weight: 700;
    color: #FFFFFF;
    margin: 0;
    line-height: 1.15;
}
.sub-title {
    font-size: 13px;
    color: var(--text-muted);
    margin-top: 4px;
}

.telemetry-bar {
    background: linear-gradient(90deg, rgba(0,212,255,0.08) 0%, rgba(18,27,46,0.95) 100%);
    border: 1px solid var(--border-subtle);
    border-left: 3px solid var(--accent-cyan);
    border-radius: 6px;
    padding: 10px 16px;
    margin-bottom: 20px;
    display: flex;
    flex-wrap: wrap;
    gap: 24px;
    align-items: center;
    font-size: 13px;
}
.tel-item {
    display: flex;
    flex-direction: column;
}
.tel-label {
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--text-muted);
}
.tel-value {
    font-family: 'JetBrains Mono', monospace;
    font-weight: 600;
    color: #FFFFFF;
    font-size: 13px;
}
.live-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    background-color: var(--status-ok);
    border-radius: 50%;
    margin-right: 6px;
    box-shadow: 0 0 8px var(--status-ok);
}

.kpi-card {
    background-color: var(--bg-panel);
    border: 1px solid var(--border-subtle);
    border-radius: 8px;
    padding: 18px 20px;
    height: 100%;
}
.kpi-card-ok {
    background: linear-gradient(145deg, rgba(16,185,129,0.12) 0%, var(--bg-panel) 70%);
    border: 1px solid rgba(16,185,129,0.45);
    border-radius: 8px;
    padding: 18px 20px;
}
.kpi-card-crit {
    background: linear-gradient(145deg, rgba(239,68,68,0.16) 0%, var(--bg-panel) 70%);
    border: 1px solid rgba(239,68,68,0.55);
    border-radius: 8px;
    padding: 18px 20px;
}
.kpi-label {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: var(--text-muted);
    margin-bottom: 6px;
}
.kpi-val-mono {
    font-family: 'JetBrains Mono', monospace;
    font-size: 28px;
    font-weight: 700;
    color: #FFFFFF;
    line-height: 1.2;
}
.kpi-sub {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    color: var(--text-muted);
    margin-top: 6px;
}
.badge-ok {
    display: inline-block;
    background: rgba(16,185,129,0.2);
    color: #34D399;
    border: 1px solid rgba(16,185,129,0.4);
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 4px;
    margin-bottom: 8px;
}
.badge-crit {
    display: inline-block;
    background: rgba(239,68,68,0.22);
    color: #F87171;
    border: 1px solid rgba(239,68,68,0.5);
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 4px;
    margin-bottom: 8px;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 1px solid var(--border-subtle);
}
.stTabs [data-baseweb="tab"] {
    background-color: transparent;
    border: 1px solid transparent;
    color: var(--text-muted);
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 600;
    font-size: 14px;
    padding: 8px 16px;
}
.stTabs [aria-selected="true"] {
    background-color: var(--bg-panel) !important;
    border: 1px solid var(--border-subtle) !important;
    border-bottom: 2px solid var(--accent-cyan) !important;
    color: #FFFFFF !important;
}

.stButton > button {
    background-color: rgba(0, 212, 255, 0.12);
    color: var(--accent-cyan);
    border: 1px solid rgba(0, 212, 255, 0.4);
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 600;
    border-radius: 6px;
    transition: all 0.2s ease;
}
.stButton > button:hover {
    background-color: rgba(0, 212, 255, 0.22);
    border-color: var(--accent-cyan);
    color: #FFFFFF;
}
</style>
""", unsafe_allow_html=True)

COORDENADAS_REGIONES = {
    'ORI': {'lat': 19.1738, 'lon': -96.1342, 'sede': 'Veracruz / Puebla / Sureste'},
    'CEN': {'lat': 19.4326, 'lon': -99.1332, 'sede': 'Valle de Mexico / Centro'},
    'OCC': {'lat': 20.6597, 'lon': -103.3496, 'sede': 'Jalisco / Bajio'},
    'NES': {'lat': 25.6866, 'lon': -100.3161, 'sede': 'Nuevo Leon / Tamaulipas'},
    'NOR': {'lat': 29.0729, 'lon': -110.9559, 'sede': 'Sonora / Sinaloa'},
    'NTE': {'lat': 28.6353, 'lon': -106.0889, 'sede': 'Chihuahua / Durango'},
    'PEN': {'lat': 20.9674, 'lon': -89.5926, 'sede': 'Yucatan / Quintana Roo'},
    'BCA': {'lat': 32.6245, 'lon': -115.4523, 'sede': 'Baja California Norte'},
}

ESTADO_A_CENACE = {
    'veracruz': 'ORI', 'puebla': 'ORI', 'tlaxcala': 'ORI', 'oaxaca': 'ORI', 'chiapas': 'ORI', 'tabasco': 'ORI',
    'mexico city': 'CEN', 'ciudad de mexico': 'CEN', 'mexico': 'CEN', 'estado de mexico': 'CEN', 'morelos': 'CEN', 'hidalgo': 'CEN', 'guerrero': 'CEN',
    'jalisco': 'OCC', 'guanajuato': 'OCC', 'michoacan': 'OCC', 'queretaro': 'OCC', 'san luis potosi': 'OCC', 'aguascalientes': 'OCC', 'colima': 'OCC', 'nayarit': 'OCC',
    'nuevo leon': 'NES', 'tamaulipas': 'NES', 'coahuila': 'NES',
    'sonora': 'NOR', 'sinaloa': 'NOR',
    'chihuahua': 'NTE', 'durango': 'NTE',
    'yucatan': 'PEN', 'quintana roo': 'PEN', 'campeche': 'PEN',
    'baja california': 'BCA'
}

def normalizar_texto(txt):
    reemplazos = {'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u'}
    t = str(txt).lower().strip()
    for k, v in reemplazos.items():
        t = t.replace(k, v)
    return t

@st.cache_resource
def cargar_sistema():
    bundle = joblib.load('models/gridload_nacional.joblib')
    cols = [
        'Area', 'Fecha', 'Hora_num', 'Dia_Semana', 'Es_Fin_Semana', 'Mes',
        'Temp_C', 'Humedad_pct', 'Sensacion_Termica_C',
        'Demanda_1h_antes', 'Demanda_24h_antes', 'Demanda_MWh'
    ]
    df = pd.read_csv('data/dataset_gridload_nacional_AB.csv', usecols=cols)
    return bundle, df

@st.cache_data(ttl=600)
def obtener_telemetria_en_vivo():
    # Predeterminado a Veracruz (ORI) si el servidor corre en la nube (Render EE. UU.)
    ubicacion = {
        'ciudad': 'Veracruz', 'estado': 'Veracruz',
        'lat': 19.1738, 'lon': -96.1342,
        'tz': 'America/Mexico_City', 'area_cenace': 'ORI'
    }
    try:
        r_geo = requests.get(
            "http://ip-api.com/json/?fields=status,countryCode,city,regionName,lat,lon,timezone",
            timeout=4
        ).json()
        if r_geo.get('status') == 'success' and r_geo.get('countryCode') == 'MX':
            estado_norm = normalizar_texto(r_geo.get('regionName', ''))
            area_detectada = 'ORI'
            for clave, cod in ESTADO_A_CENACE.items():
                if clave in estado_norm:
                    area_detectada = cod
                    break
            ubicacion = {
                'ciudad': r_geo.get('city', 'Veracruz'),
                'estado': r_geo.get('regionName', 'Veracruz'),
                'lat': float(r_geo.get('lat', 19.1738)),
                'lon': float(r_geo.get('lon', -96.1342)),
                'tz': r_geo.get('timezone', 'America/Mexico_City'),
                'area_cenace': area_detectada
            }
    except Exception:
        pass

    try:
        ahora = datetime.now(ZoneInfo(ubicacion['tz']))
    except Exception:
        ahora = datetime.now()

    clima = {'temp': 27.0, 'humedad': 75, 'sensacion': 29.0}
    try:
        url_meteo = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={ubicacion['lat']}&longitude={ubicacion['lon']}"
            f"&current=temperature_2m,relative_humidity_2m,apparent_temperature&timezone=auto"
        )
        r_met = requests.get(url_meteo, timeout=4).json()
        if 'current' in r_met:
            curr = r_met['current']
            clima = {
                'temp': float(curr['temperature_2m']),
                'humedad': int(curr['relative_humidity_2m']),
                'sensacion': float(curr['apparent_temperature'])
            }
    except Exception:
        pass

    return {
        **ubicacion, **clima,
        'fecha_str': ahora.strftime('%Y-%m-%d'),
        'hora_str': ahora.strftime('%H:%M'),
        'hora_num': int(ahora.hour),
        'dia_semana': int(ahora.weekday()),
        'mes': int(ahora.month)
    }

bundle, df = cargar_sistema()
regiones_dict = bundle['regiones']
features = bundle['features']
telemetria = obtener_telemetria_en_vivo()

if 'inicializado' not in st.session_state:
    st.session_state.area_sel = telemetria['area_cenace'] if telemetria['area_cenace'] in regiones_dict else 'ORI'
    st.session_state.hora = telemetria['hora_num']
    st.session_state.dia_semana = telemetria['dia_semana']
    st.session_state.mes = telemetria['mes']
    st.session_state.temp = telemetria['temp']
    st.session_state.humedad = telemetria['humedad']
    st.session_state.inicializado = True

def sincronizar_en_vivo():
    st.cache_data.clear()
    t_nueva = obtener_telemetria_en_vivo()
    st.session_state.area_sel = t_nueva['area_cenace'] if t_nueva['area_cenace'] in regiones_dict else 'ORI'
    st.session_state.hora = t_nueva['hora_num']
    st.session_state.dia_semana = t_nueva['dia_semana']
    st.session_state.mes = t_nueva['mes']
    st.session_state.temp = t_nueva['temp']
    st.session_state.humedad = t_nueva['humedad']

# ENCABEZADO TÉCNICO SUPERIOR
st.markdown(f"""
<div class="top-header">
    <div>
        <div class="sys-tag">SISTEMA ELECTRICO NACIONAL // CENACE TELEMETRY &amp; LOAD FORECASTING</div>
        <h1 class="main-title">GRIDLOAD CONTROL CENTER</h1>
        <div class="sub-title">Plataforma Predictiva de Demanda Horaria y Deteccion de Sobrecarga Regional &mdash; {len(df):,} registros auditados ({bundle['rango']})</div>
    </div>
    <div style="text-align: right;">
        <span class="sys-tag">ARQUITECTURA ML</span><br>
        <span class="mono" style="font-size: 12px; color: #94A3B8;">RANDOM FOREST ENSEMBLE v2.4</span>
    </div>
</div>
""", unsafe_allow_html=True)

# BARRA DE TELEMETRÍA EN VIVO
st.markdown(f"""
<div class="telemetry-bar">
    <div class="tel-item">
        <span class="tel-label">ESTADO DE ENLACE</span>
        <span class="tel-value"><span class="live-dot"></span>TELEMETRIA ACTIVA</span>
    </div>
    <div class="tel-item">
        <span class="tel-label">UBICACION OPERATIVA</span>
        <span class="tel-value">{telemetria['ciudad'].upper()}, {telemetria['estado'].upper()}</span>
    </div>
    <div class="tel-item">
        <span class="tel-label">GERENCIA ASIGNADA</span>
        <span class="tel-value" style="color: #00D4FF;">{telemetria['area_cenace']}</span>
    </div>
    <div class="tel-item">
        <span class="tel-label">FECHA Y HORA LOCAL</span>
        <span class="tel-value">{telemetria['fecha_str']} // {telemetria['hora_str']} HRS</span>
    </div>
    <div class="tel-item">
        <span class="tel-label">CONDICION METEOROLOGICA</span>
        <span class="tel-value">{telemetria['temp']} &deg;C (ST {telemetria['sensacion']} &deg;C / HR {telemetria['humedad']}%)</span>
    </div>
</div>
""", unsafe_allow_html=True)

# BARRA LATERAL DE CONTROL
st.sidebar.markdown('<div class="sys-tag">01 // SINCRONIZACION Y ZONA</div>', unsafe_allow_html=True)
st.sidebar.button("SINCRONIZAR TELEMETRIA EN VIVO", on_click=sincronizar_en_vivo, use_container_width=True)

codigos = list(regiones_dict.keys())
area_sel = st.sidebar.selectbox(
    "Gerencia de Control Regional",
    codigos,
    key="area_sel",
    format_func=lambda c: f"[{c}] {regiones_dict[c]['nombre']}"
)

reg_info = regiones_dict[area_sel]
clf = reg_info['clf']
reg = reg_info['reg']
umbral = reg_info['umbral']
df_reg = df[df['Area'] == area_sel].copy()

st.sidebar.markdown("---")
st.sidebar.markdown('<div class="sys-tag">02 // PARAMETROS DE SIMULACION</div>', unsafe_allow_html=True)

escenario = st.sidebar.selectbox(
    "Perfil de Carga Predefinido",
    [
        "Telemetria Actual / Ajuste Manual",
        "Escenario A: Madrugada Frente Frio (04:00)",
        "Escenario B: Ola de Calor Critica (16:00)",
        "Escenario C: Tarde Templada Fin de Semana"
    ]
)

if escenario == "Escenario A: Madrugada Frente Frio (04:00)":
    st.session_state.hora, st.session_state.dia_semana, st.session_state.mes, st.session_state.temp, st.session_state.humedad = 4, 2, 1, 15.0, 82
elif escenario == "Escenario B: Ola de Calor Critica (16:00)":
    st.session_state.hora, st.session_state.dia_semana, st.session_state.mes, st.session_state.temp, st.session_state.humedad = 16, 3, 5, 36.5, 75
elif escenario == "Escenario C: Tarde Templada Fin de Semana":
    st.session_state.hora, st.session_state.dia_semana, st.session_state.mes, st.session_state.temp, st.session_state.humedad = 14, 6, 10, 24.5, 65

hora = st.sidebar.slider("Hora de Operacion (00 - 23 hrs)", 0, 23, key="hora")
dias_nombres = ["Lunes", "Martes", "Miercoles", "Jueves", "Viernes", "Sabado", "Domingo"]
dia_semana = st.sidebar.selectbox("Dia de la Semana", range(7), key="dia_semana", format_func=lambda x: dias_nombres[x])
mes = st.sidebar.slider("Mes del Calendario", 1, 12, key="mes")
temp = st.sidebar.slider("Temperatura Ambiente (°C)", 5.0, 45.0, step=0.1, key="temp")
humedad = st.sidebar.slider("Humedad Relativa (%)", 15, 100, key="humedad")

if abs(temp - telemetria['temp']) < 0.15 and humedad == telemetria['humedad']:
    sensacion = telemetria['sensacion']
else:
    sensacion = round(temp + (0.08 * (humedad - 50)) if temp > 24 else temp, 1)

st.sidebar.markdown(f"""
<div style="background:#121B2E; border:1px solid #1E2D4A; padding:10px; border-radius:6px; margin-top:8px;">
    <div class="tel-label">SENSACION TERMICA CALCULADA</div>
    <div class="mono" style="font-size:15px; color:#00D4FF; font-weight:700;">{sensacion} &deg;C</div>
    <div class="tel-label" style="margin-top:6px;">UMBRAL CRITICO P85 ({area_sel})</div>
    <div class="mono" style="font-size:14px; color:#F1F5F9;">{umbral:,.2f} MWh</div>
</div>
""", unsafe_allow_html=True)

def estimar_inercia(df_zona, h, t, t_media):
    sub_h = df_zona[df_zona['Hora_num'] == h]
    b1 = float(sub_h['Demanda_1h_antes'].median())
    b24 = float(sub_h['Demanda_24h_antes'].median())
    factor = 1 + max(0.0, (t - t_media)) * 0.018
    return b1 * factor, b24 * factor

d1, d24 = estimar_inercia(df_reg, hora, temp, reg_info['temp_media'])

entrada = pd.DataFrame([{
    'Hora_num': hora, 'Dia_Semana': dia_semana, 'Es_Fin_Semana': 1 if dia_semana >= 5 else 0,
    'Mes': mes, 'Temp_C': temp, 'Humedad_pct': humedad, 'Sensacion_Termica_C': sensacion,
    'Demanda_1h_antes': d1, 'Demanda_24h_antes': d24
}])

clase_pred = clf.predict(entrada)[0]
prob_B = clf.predict_proba(entrada)[0][1]
mwh_pred = reg.predict(entrada)[0]
saturacion = (mwh_pred / umbral) * 100

# PESTAÑAS DE NAVEGACIÓN TÉCNICA
tab1, tab2, tab3, tab4 = st.tabs([
    "DESPACHO Y MONITOREO EN VIVO",
    "PROYECCION HORARIA 24H",
    "MAPA Y RED NACIONAL (8 REGIONES)",
    "AUDITORIA DE MODELOS ML"
])

with tab1:
    col_estado, col_gauge, col_metrics = st.columns([1.25, 1.15, 1])

    with col_estado:
        if clase_pred == 1:
            st.markdown(f"""
            <div class="kpi-card-crit">
                <span class="badge-crit">CLASE B (1) // ALERTA DE SOBRECARGA</span>
                <div class="kpi-val-mono" style="color:#F87171;">PICO CRITICO DETECTADO</div>
                <div class="kpi-sub">Probabilidad de Riesgo: <strong style="color:#FFFFFF;">{prob_B*100:.1f}%</strong></div>
                <hr style="border-color: rgba(239,68,68,0.25); margin: 12px 0;">
                <div style="font-size:12.5px; color:#CBD5E1; line-height:1.5;">
                    <strong>Protocolo CENACE ({area_sel}):</strong> Despachar unidades de reserva rodante, activar generacion de respaldo y monitorear enlaces de transmision troncal.
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="kpi-card-ok">
                <span class="badge-ok">CLASE A (0) // OPERACION NOMINAL</span>
                <div class="kpi-val-mono" style="color:#34D399;">SISTEMA ESTABLE</div>
                <div class="kpi-sub">Probabilidad de Riesgo: <strong style="color:#FFFFFF;">{prob_B*100:.1f}%</strong></div>
                <hr style="border-color: rgba(16,185,129,0.25); margin: 12px 0;">
                <div style="font-size:12.5px; color:#CBD5E1; line-height:1.5;">
                    <strong>Protocolo CENACE ({area_sel}):</strong> Mantener programa base de generacion economica. Reserva operativa dentro de banda de seguridad.
                </div>
            </div>
            """, unsafe_allow_html=True)

    with col_gauge:
        color_aguja = "#EF4444" if saturacion >= 100 else ("#F59E0B" if saturacion >= 90 else "#00D4FF")
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=mwh_pred,
            number={'suffix': " MWh", 'font': {'family': 'JetBrains Mono', 'size': 24, 'color': '#FFFFFF'}},
            delta={'reference': umbral, 'increasing': {'color': "#EF4444"}, 'decreasing': {'color': "#10B981"}, 'font': {'family': 'JetBrains Mono', 'size': 13}},
            title={'text': f"CARGA ESTIMADA VS UMBRAL P85 ({saturacion:.1f}%)", 'font': {'family': 'Space Grotesk', 'size': 12, 'color': '#94A3B8'}},
            gauge={
                'axis': {'range': [df_reg['Demanda_MWh'].min()*0.9, df_reg['Demanda_MWh'].max()*1.08], 'tickcolor': "#64748B", 'tickfont': {'size': 10, 'family': 'JetBrains Mono'}},
                'bar': {'color': color_aguja, 'thickness': 0.28},
                'bgcolor': "#0B111E",
                'borderwidth': 1,
                'bordercolor': "#1E2D4A",
                'steps': [
                    {'range': [0, umbral * 0.90], 'color': 'rgba(16, 185, 129, 0.14)'},
                    {'range': [umbral * 0.90, umbral], 'color': 'rgba(245, 158, 11, 0.18)'},
                    {'range': [umbral, df_reg['Demanda_MWh'].max()*1.15], 'color': 'rgba(239, 68, 68, 0.22)'}
                ],
                'threshold': {'line': {'color': "#EF4444", 'width': 3}, 'thickness': 0.8, 'value': umbral}
            }
        ))
        fig_gauge.update_layout(
            height=225, margin=dict(l=20, r=20, t=40, b=10),
            paper_bgcolor='rgba(18,27,46,0.9)', font={'color': '#F1F5F9'}
        )
        st.plotly_chart(fig_gauge, use_container_width=True)

    with col_metrics:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">EXACTITUD CLASIFICADOR ({area_sel})</div>
            <div class="kpi-val-mono" style="color:#00D4FF;">{reg_info['accuracy_rf']*100:.2f}%</div>
            <div class="kpi-sub">F1-Score Clase B: {reg_info['f1_B']:.3f}</div>
            <hr style="border-color: #1E2D4A; margin: 12px 0;">
            <div class="kpi-label">PRECISION REGRESOR (R&sup2; / MAE)</div>
            <div class="kpi-val-mono" style="font-size:22px;">{reg_info['r2_score']:.4f}</div>
            <div class="kpi-sub">Error Medio: &plusmn;{reg_info['mae_mwh']:.1f} MWh</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(f"#### Serie Temporal: Demanda Real CENACE vs. Prediccion ({reg_info['nombre']})")
    df_sem = df_reg.tail(168).copy()
    df_sem['Pred_MWh'] = reg.predict(df_sem[features])
    df_sem['Timestamp'] = df_sem['Fecha'] + " " + df_sem['Hora_num'].astype(str).str.zfill(2) + ":00"

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df_sem['Timestamp'], y=df_sem['Demanda_MWh'],
        name='Demanda Real CENACE (MWh)',
        line=dict(color='#00D4FF', width=2.2),
        fill='tozeroy', fillcolor='rgba(0, 212, 255, 0.06)'
    ))
    fig.add_trace(go.Scatter(
        x=df_sem['Timestamp'], y=df_sem['Pred_MWh'],
        name='Modelo GridLoad AI (MWh)',
        line=dict(color='#F59E0B', width=2, dash='dash')
    ))
    fig.add_hline(
        y=umbral, line_dash="dot", line_color="#EF4444",
        annotation_text=f"LIMITE CRITICO P85 ({umbral:,.0f} MWh)",
        annotation_font=dict(family="JetBrains Mono", size=11, color="#EF4444")
    )
    fig.update_layout(
        height=350, margin=dict(l=10, r=10, t=20, b=10),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(18,27,46,0.5)',
        font=dict(family='Inter', color='#CBD5E1'),
        xaxis=dict(gridcolor='#1E2D4A', showgrid=True),
        yaxis=dict(gridcolor='#1E2D4A', title="Demanda (MWh)"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.markdown(f"#### Simulacion de Despacho Horario (24 Horas) &mdash; Gerencia {area_sel}")
    st.caption("Modelado de curva termica diaria y deteccion de ventanas horarias con riesgo de saturacion Clase B.")

    filas_24h = []
    for h in range(24):
        perfil_t = temp - 4.5 * np.cos((h - 15) * np.pi / 12)
        sens_h = round(perfil_t + (0.08 * (humedad - 50)) if perfil_t > 24 else perfil_t, 1)
        in_1, in_24 = estimar_inercia(df_reg, h, perfil_t, reg_info['temp_media'])
        filas_24h.append({
            'Hora_num': h, 'Dia_Semana': dia_semana, 'Es_Fin_Semana': 1 if dia_semana >= 5 else 0,
            'Mes': mes, 'Temp_C': round(perfil_t, 1), 'Humedad_pct': humedad,
            'Sensacion_Termica_C': sens_h, 'Demanda_1h_antes': in_1, 'Demanda_24h_antes': in_24
        })
    df_24 = pd.DataFrame(filas_24h)
    df_24['Demanda_Estimada_MWh'] = reg.predict(df_24[features])
    df_24['Estado'] = np.where(clf.predict(df_24[features]) == 1, 'Clase B (Critico)', 'Clase A (Nominal)')
    df_24['Hora_Etiqueta'] = df_24['Hora_num'].astype(str).str.zfill(2) + ":00"

    horas_criticas = df_24[df_24['Estado'] == 'Clase B (Critico)']['Hora_Etiqueta'].tolist()
    if horas_criticas:
        st.markdown(f"""
        <div class="kpi-card-crit" style="margin-bottom:16px; padding:12px 18px;">
            <span class="badge-crit">VENTANA DE RIESGO IDENTIFICADA</span>
            <div class="mono" style="font-size:14px; color:#FFFFFF;">Horas proyectadas en Clase B: <strong>{', '.join(horas_criticas)}</strong></div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="kpi-card-ok" style="margin-bottom:16px; padding:12px 18px;">
            <span class="badge-ok">PERFIL NOMINAL</span>
            <div class="mono" style="font-size:14px; color:#FFFFFF;">Las 24 horas del ciclo proyectado operan por debajo del umbral critico P85.</div>
        </div>
        """, unsafe_allow_html=True)

    fig24 = px.bar(
        df_24, x='Hora_Etiqueta', y='Demanda_Estimada_MWh', color='Estado',
        color_discrete_map={'Clase A (Nominal)': '#10B981', 'Clase B (Critico)': '#EF4444'},
        labels={'Hora_Etiqueta': 'Hora del Dia', 'Demanda_Estimada_MWh': 'Demanda Proyectada (MWh)'}
    )
    fig24.add_hline(y=umbral, line_dash="dash", line_color="#00D4FF", annotation_text=f"Umbral P85 ({umbral:,.0f} MWh)")
    fig24.update_layout(
        height=390, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(18,27,46,0.5)',
        font=dict(family='Inter', color='#CBD5E1'),
        xaxis=dict(gridcolor='#1E2D4A'), yaxis=dict(gridcolor='#1E2D4A')
    )
    st.plotly_chart(fig24, use_container_width=True)

with tab3:
    st.markdown("#### Distribucion Geografica y Estres Simultaneo del Sistema Electrico Nacional")
    st.caption(f"Evaluacion paralela de las 8 Gerencias Regionales a las {hora:02d}:00 hrs bajo temperatura de {temp} °C.")

    resumen_nac = []
    for cod, info in regiones_dict.items():
        sub_z = df[df['Area'] == cod]
        i1, i24 = estimar_inercia(sub_z, hora, temp, info['temp_media'])
        row_x = pd.DataFrame([{
            'Hora_num': hora, 'Dia_Semana': dia_semana, 'Es_Fin_Semana': 1 if dia_semana >= 5 else 0,
            'Mes': mes, 'Temp_C': temp, 'Humedad_pct': humedad, 'Sensacion_Termica_C': sensacion,
            'Demanda_1h_antes': i1, 'Demanda_24h_antes': i24
        }])
        pred_c = info['clf'].predict(row_x)[0]
        pred_m = info['reg'].predict(row_x)[0]
        sat_pct = (pred_m / info['umbral']) * 100
        coords = COORDENADAS_REGIONES.get(cod, {'lat': 23.0, 'lon': -102.0, 'sede': info['nombre']})
        resumen_nac.append({
            'Codigo': cod,
            'Gerencia': info['nombre'],
            'Sede': coords['sede'],
            'lat': coords['lat'],
            'lon': coords['lon'],
            'Demanda_MWh': round(pred_m, 1),
            'Umbral_P85_MWh': round(info['umbral'], 1),
            'Saturacion_pct': round(sat_pct, 1),
            'Estado': 'CLASE B (CRITICO)' if pred_c == 1 else 'CLASE A (NOMINAL)'
        })

    df_nac_view = pd.DataFrame(resumen_nac).sort_values('Saturacion_pct', ascending=False)

    col_map, col_tbl = st.columns([1.15, 1])
    with col_map:
        fig_map = px.scatter_geo(
            df_nac_view, lat='lat', lon='lon',
            color='Estado', size='Demanda_MWh',
            hover_name='Gerencia',
            hover_data={'Demanda_MWh': True, 'Saturacion_pct': True, 'lat': False, 'lon': False},
            text='Codigo',
            color_discrete_map={'CLASE A (NOMINAL)': '#10B981', 'CLASE B (CRITICO)': '#EF4444'},
            size_max=28
        )
        fig_map.update_geos(
            scope='north america',
            center=dict(lat=23.8, lon=-102.0),
            projection_scale=4.3,
            showland=True, landcolor='#121B2E',
            showocean=True, oceancolor='#0B111E',
            showcountries=True, countrycolor='#2D4263',
            showsubunits=True, subunitcolor='#1E2D4A',
            bgcolor='rgba(0,0,0,0)'
        )
        fig_map.update_traces(textposition='top center', textfont=dict(family='JetBrains Mono', size=11, color='#FFFFFF'))
        fig_map.update_layout(
            height=410, margin=dict(l=0, r=0, t=10, b=0),
            paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#F1F5F9'),
            legend=dict(orientation="h", yanchor="bottom", y=0.02, xanchor="left", x=0.02)
        )
        st.plotly_chart(fig_map, use_container_width=True)

    with col_tbl:
        st.dataframe(
            df_nac_view[['Codigo', 'Sede', 'Demanda_MWh', 'Saturacion_pct', 'Estado']],
            use_container_width=True, hide_index=True, height=410
        )

with tab4:
    st.markdown(f"#### Auditoria Tecnica y Validacion Estadistica &mdash; Gerencia {area_sel}")
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("**Comparativa de Rendimiento (Benchmarking)**")
        df_bench = pd.DataFrame({
            'Arquitectura Evaluada': ['Random Forest Classifier (Produccion)', 'Regresion Logistica (Baseline Lineal)'],
            'Exactitud (Test 20%)': [f"{reg_info['accuracy_rf']*100:.2f}%", f"{reg_info['accuracy_lr']*100:.2f}%"],
            'Ventaja': [f"+{(reg_info['accuracy_rf'] - reg_info['accuracy_lr'])*100:.2f}%", "Referencia base"]
        })
        st.dataframe(df_bench, use_container_width=True, hide_index=True)

        st.markdown("**Matriz de Confusion (Conjunto de Prueba)**")
        mc = np.array(reg_info['matriz_confusion'])
        fig_mc = px.imshow(
            mc, text_auto=True, color_continuous_scale='Tealgrn',
            x=['Predicho: Clase A', 'Predicho: Clase B'],
            y=['Real: Clase A', 'Real: Clase B']
        )
        fig_mc.update_layout(
            height=290, margin=dict(l=10, r=10, t=20, b=10),
            paper_bgcolor='rgba(0,0,0,0)', font=dict(family='JetBrains Mono', color='#CBD5E1')
        )
        st.plotly_chart(fig_mc, use_container_width=True)

    with col_b:
        st.markdown("**Importancia Relativa de Variables (Feature Importance)**")
        imp_df = pd.DataFrame({
            'Variable': list(reg_info['importancias'].keys()),
            'Peso (%)': [v * 100 for v in reg_info['importancias'].values()]
        }).sort_values('Peso (%)', ascending=True)
        fig_imp = px.bar(
            imp_df, x='Peso (%)', y='Variable', orientation='h',
            color='Peso (%)', color_continuous_scale=['#1E2D4A', '#00D4FF']
        )
        fig_imp.update_layout(
            height=410, showlegend=False, coloraxis_showscale=False,
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(18,27,46,0.5)',
            font=dict(family='JetBrains Mono', size=11, color='#CBD5E1'),
            xaxis=dict(gridcolor='#1E2D4A'), yaxis=dict(gridcolor='#1E2D4A')
        )
        st.plotly_chart(fig_imp, use_container_width=True)