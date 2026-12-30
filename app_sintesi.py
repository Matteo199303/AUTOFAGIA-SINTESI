import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Impostazione del tema grafico per i plot
sns.set_theme(style='whitegrid')

# Configurazione della pagina Streamlit
st.set_page_config(
    page_title='Autophagy & Metabolic Switch Tracker',
    page_icon='🧬',
    layout='wide',
    initial_sidebar_state='expanded'
)

# Titolo dell'applicazione
st.title("🧬 Autophagy & Metabolic Switch Tracker")
st.markdown("""
Benvenuto nel simulatore interattivo del **Modello Fisiologico dell'Autofagia e del Fattore K di Prestazione**.
Questo applicativo quantifica e mostra visivamente la transizione metabolica che avviene durante il digiuno prolungato,
confrontando un profilo sedentario standard con un profilo attivo personalizzabile.
""")
st.warning(
    "Questo simulatore è solo illustrativo: le formule e i risultati non sono validati "
    "clinicamente, non misurano l'autofagia e non forniscono indicazioni mediche. "
    "Non usare i risultati per pianificare digiuni o attività fisica: digiuni prolungati "
    "e sforzi intensi possono comportare rischi. Per consigli sulla salute, consulta "
    "un professionista sanitario."
)

# --- SIDEBAR - PARAMETRI DI SIMULAZIONE ---
st.sidebar.header('⚙️ Parametri Fisiologici')

hours = st.sidebar.slider(
    'Ore Massime di Digiuno (t)',
    min_value=24,
    max_value=120,
    value=96,
    step=12
)

exertion = st.sidebar.slider(
    'Livello di Sforzo Fisico (S)',
    min_value=0.0,
    max_value=3.0,
    value=1.8,
    step=0.1,
    help='0.0 = Sedentario, 1.5 = Attivo / Camminatore, 3.0 = Sforzo Estremo (Atleta di Resistenza)'
)

gluc_init = st.sidebar.slider(
    'Glicemia Iniziale (mg/dL)',
    min_value=50.0,
    max_value=120.0,
    value=85.0,
    step=5.0
)

ket_init = st.sidebar.slider(
    'Chetoni Iniziali (mmol/L)',
    min_value=0.1,
    max_value=1.5,
    value=0.3,
    step=0.1
)

# --- FUNZIONE CORE DI SIMULAZIONE METABOLICA ---
def simula_risposta_metabolica(ore_digiuno, sforzo, glicemia_iniziale, chetoni_iniziali):
    t = np.linspace(0, ore_digiuno, 500)
    shift = sforzo * 12

    # Dinamica glucosio e chetoni nel tempo
    glicemia = np.clip(glicemia_iniziale - (t * 0.3 * (1 + 0.5 * sforzo)), 45, glicemia_iniziale)
    chetoni = np.clip(chetoni_iniziali + (t * 0.04 * (1 + 0.8 * sforzo)), chetoni_iniziali, 6.0)
    gki = (glicemia / 18.016) / chetoni

    # Formule del modello fisiologico
    t_half = 48 - shift
    autofagia = 100 / (1 + np.exp(-0.1 * (t - t_half)))
    K_pot = 5 / (1 + np.exp(-0.08 * (t - (36 - shift))))
    F_K = K_pot * (1 + 0.15 * sforzo) * np.exp(-0.25 * gki)

    return pd.DataFrame({
        'Tempo': t,
        'Glicemia': glicemia,
        'Chetoni': chetoni,
        'GKI': gki,
        'Autofagia': autofagia,
        'Fattore_K': F_K
    })

# --- ELABORAZIONE DATI SIMULAZIONE ---
df_sedentario = simula_risposta_metabolica(hours, 0.0, 95.0, 0.2)
df_attivo = simula_risposta_metabolica(hours, exertion, gluc_init, ket_init)

# --- METRICHE PRINCIPALI IN EVIDENZA ---
st.subheader("📊 Traguardi Biologici Raggiunti (Profilo Selezionato)")

try:
    t_50 = df_attivo[df_attivo['Autofagia'] >= 50]['Tempo'].iloc[0]
    t_50_str = f"{round(t_50, 1)} ore"
except IndexError:
    t_50_str = "N/A"

try:
    t_90 = df_attivo[df_attivo['Autofagia'] >= 90]['Tempo'].iloc[0]
    t_90_str = f"{round(t_90, 1)} ore"
except IndexError:
    t_90_str = "N/A"

gki_final = df_attivo['GKI'].iloc[-1]
fk_final = df_attivo['Fattore_K'].iloc[-1]

m_col1, m_col2, m_col3, m_col4 = st.columns(4)
with m_col1:
    st.metric(label="Inizio Autofagia Signficativa (50%)", value=t_50_str)
with m_col2:
    st.metric(label="Inizio Autofagia Profonda (90%)", value=t_90_str)
with m_col3:
    st.metric(
        label="Indice GKI Finale",
        value=f"{round(gki_final, 2)}",
        delta="Ottimale / Chetosi Terapeutica (< 1.0)" if gki_final < 1.0 else "Chetosi Moderata"
    )
with m_col4:
    st.metric(label="Fattore K di Prestazione Massimo", value=f"{round(fk_final, 2)}")

# --- VISUALIZZAZIONE GRAFICA COMPARATIVA ---
st.markdown("--- ")
st.subheader("📈 Dinamiche Temporali")

g_col1, g_col2 = st.columns(2)

with g_col1:
    fig1, ax1 = plt.subplots(figsize=(10, 5))
    ax1.plot(df_sedentario['Tempo'], df_sedentario['Autofagia'], label='Soggetto Sedentario Controllo', color='#1f77b4', linestyle='--', lw=2.5)
    ax1.plot(df_attivo['Tempo'], df_attivo['Autofagia'], label='Profilo Personalizzato Selezionato', color='#2ca02c', lw=3)
    ax1.axhline(50, color='gray', linestyle=':', alpha=0.6, label='Soglia Attivazione (50%)')
    ax1.axhline(90, color='gray', linestyle=':', alpha=0.6, label='Soglia Profonda (90%)')
    ax1.set_title("Evoluzione del Flusso Autofagico (%)", fontsize=14, fontweight='bold')
    ax1.set_xlabel("Ore di Digiuno", fontsize=12)
    ax1.set_ylabel("Intensità Autofagia (%)", fontsize=12)
    ax1.grid(True, alpha=0.3)
    ax1.legend()
    st.pyplot(fig1)

with g_col2:
    fig2, ax2 = plt.subplots(figsize=(10, 5))
    ax2.plot(df_sedentario['Tempo'], df_sedentario['Fattore_K'], label='Soggetto Sedentario Controllo', color='#d62728', linestyle='--', lw=2.5)
    ax2.plot(df_attivo['Tempo'], df_attivo['Fattore_K'], label='Profilo Personalizzato Selezionato', color='#9467bd', lw=3)
    ax2.set_title("Fattore K di Prestazione ($F_K$)", fontsize=14, fontweight='bold')
    ax2.set_xlabel("Ore di Digiuno", fontsize=12)
    ax2.set_ylabel("Valore Fattore K", fontsize=12)
    ax2.grid(True, alpha=0.3)
    ax2.legend()
    st.pyplot(fig2)

# --- STRATEGIE DI BIOHACKING (DESCRIZIONE CORRELATA) ---
st.markdown("--- ")
st.subheader("🛠️ Ipotesi rappresentate dal modello (non indicazioni)")

b_col1, b_col2, b_col3 = st.columns(3)
with b_col1:
    st.markdown("### 🥦 Ketogenic Priming")
    st.write("Il modello rappresenta la chetosi iniziale come un possibile fattore associato alla transizione metabolica; non stima tempi clinici né dimostra effetti sull'autofagia.")
with b_col2:
    st.markdown("### ⚡ Sforzo Fisico Strategico (HIIT)")
    st.write("L'attività fisica e il digiuno hanno effetti individuali complessi. Questo modello non valuta la sicurezza dell'esercizio durante il digiuno e non costituisce un consiglio di allenamento.")
with b_col3:
    st.markdown("### 🥥 Acidi Grassi MCT")
    st.write("Il modello non rappresenta l'assunzione di MCT né può prevederne gli effetti su chetoni, glicemia o lucidità. Non usare il Fattore K come indicatore clinico.")
