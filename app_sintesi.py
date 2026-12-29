import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Impostazione tema grafico
sns.set_theme(style='whitegrid')

# Configurazione Pagina Streamlit
st.set_page_config(
    page_title='Autophagy & Metabolic Switch Tracker',
    page_icon='🧬',
    layout='wide'
)

# Titolo dell'applicazione
st.title("🧬 Modello Fisiologico dell'Autofagia e Flusso Autofagico")
st.markdown("Questo modello interattivo simula le relazioni biologiche che regolano il comportamento dell'organismo umano come 'animale da resistenza' (ispirato al cacciatore paleolitico/ultramaratoneta) in relazione al digiuno prolungato, alla chetogenesi e all'attivazione del flusso autofagico.")

# --- SIDEBAR - Parametri Utente ---
st.sidebar.header('⚙️ Parametri di Simulazione')
hours = st.sidebar.slider('Ore Massime di Digiuno (t)', min_value=24, max_value=120, value=96, step=12)
exertion = st.sidebar.selectbox(
    'Livello di Attività Fisica / Sforzo',
    options=[0.0, 1.0, 2.5],
    format_func=lambda x: 'Sedentario' if x == 0.0 else ('Camminatore' if x == 1.0 else 'Ultramaratoneta (Uomo Neolitico)')
)

# --- Funzione di Simulazione Dinamica ---
def simulate_autophagy_dynamics(hours, exertion_level):
    time = np.linspace(0, hours, 500)
    shift = exertion_level * 12
    
    # Flusso Autofagico (Sigmoide)
    t_half = 48 - shift
    autophagy = 100 / (1 + np.exp(-0.1 * (time - t_half)))
    
    # Livello di Chetoni
    ketones = 5 / (1 + np.exp(-0.08 * (time - (36 - shift))))
    
    # Percezione della fame (Inibita dai chetoni)
    hunger_mental = 80 * np.exp(-0.05 * time)
    hunger_physical = 100 / (1 + np.exp(0.15 * (time - 18)))
    hunger_actual = (hunger_mental + hunger_physical) * (1 - (ketones / 6.0))
    hunger_actual = np.clip(hunger_actual, 5, 100)
    
    # Livello di Energia Percepito
    glycogen = 100 * np.exp(-0.15 * (time + shift))
    energy = glycogen + (ketones * 15) + (autophagy * 0.3)
    adrenaline_boost = 20 * np.exp(-0.02 * (time - (24 - shift))**2)
    energy = np.clip(energy + adrenaline_boost, 15, 100)
    
    return pd.DataFrame({
        'Tempo_Ore': time,
        'Autofagia_Percentuale': autophagy,
        'Chetoni_mMol': ketones,
        'Percezione_Fame': hunger_actual,
        'Livello_Energia': energy
    })

# Esecuzione simulazione per i due scenari
df_sedentario = simulate_autophagy_dynamics(hours, 0.0)
df_attivo = simulate_autophagy_dynamics(hours, exertion)

# --- SEZIONE 1: Grafici Principali ---
col1, col2 = st.columns(2)

with col1:
    st.subheader('📈 Evoluzione del Flusso Autofagico ($A$)')
    fig1, ax1 = plt.subplots(figsize=(10, 6))
    sns.lineplot(data=df_sedentario, x='Tempo_Ore', y='Autofagia_Percentuale', label='Soggetto Sedentario', color='#3182bd', lw=3, ax=ax1)
    sns.lineplot(data=df_attivo, x='Tempo_Ore', y='Autofagia_Percentuale', label='Soggetto Selezionato', color='#de2d26', lw=3, ax=ax1)
    ax1.axhline(y=50, color='gray', linestyle=':', alpha=0.7, label='Soglia 50%')
    ax1.axhline(y=90, color='gray', linestyle=':', alpha=0.7, label='Soglia 90%')
    ax1.set_xlabel('Ore di Digiuno (t)', fontsize=12)
    ax1.set_ylabel('Intensità Autofagia (%)', fontsize=12)
    ax1.legend(fontsize=10)
    st.pyplot(fig1)

with col2:
    st.subheader('🧠 Chetogenesi vs Percezione della Fame')
    fig2, ax2 = plt.subplots(figsize=(10, 6))
    sns.lineplot(data=df_attivo, x='Tempo_Ore', y='Percezione_Fame', label='Percezione Fame (Falsa Fame)', color='orange', lw=2.5, ax=ax2)
    sns.lineplot(data=df_attivo, x='Tempo_Ore', y='Chetoni_mMol', label='Livello Chetoni (Sazietà Chimica)', color='purple', lw=2.5, ax=ax2)
    ax2.set_xlabel('Ore di Digiuno (t)', fontsize=12)
    ax2.set_ylabel('Valore Arbitrario / Concentrazione', fontsize=12)
    ax2.legend(fontsize=10)
    st.pyplot(fig2)

# --- SEZIONE 2: Andamento Energetico ---
st.subheader('⚡ Flusso Energetico e il Fenomeno della "Seconda Ripresa"')
st.markdown("Il paradosso energetico: l'energia dell'atleta non crolla, ma risale grazie al passaggio metabolico ai corpi chetonici e all'adrenalina.")
fig3, ax3 = plt.subplots(figsize=(16, 5))
sns.lineplot(data=df_attivo, x='Tempo_Ore', y='Livello_Energia', color='darkgreen', lw=3, label='Energia Totale Disponibile')
ax3.axvspan(12, 30, color='red', alpha=0.1, label='Fase di Sfinimento / Transizione')
ax3.axvspan(30, hours, color='blue', alpha=0.1, label='Fase di Adattamento (Chetosi & Autofagia)')
ax3.set_xlabel('Ore di Digiuno / Distanza Equivalente', fontsize=12)
ax3.set_ylabel('Livello Energetico Percepito', fontsize=12)
ax3.legend(fontsize=10, loc='lower right')
st.pyplot(fig3)

# --- SEZIONE 3: Analisi dei Traguardi (Milestones) ---
st.subheader("📊 Traguardi di Attivazione dell'Autofagia")
def get_milestones(df):
    try:
        h_50 = df[df['Autofagia_Percentuale'] >= 50]['Tempo_Ore'].iloc[0]
    except IndexError:
        h_50 = np.nan
    try:
        h_90 = df[df['Autofagia_Percentuale'] >= 90]['Tempo_Ore'].iloc[0]
    except IndexError:
        h_90 = np.nan
    return h_50, h_90

h_50_sed, h_90_sed = get_milestones(df_sedentario)
h_50_act, h_90_act = get_milestones(df_attivo)

m_col1, m_col2 = st.columns(2)
with m_col1:
    st.metric(
        label='Tempo per raggiungere il 50% di Autofagia',
        value=f'{round(h_50_act, 1)} ore' if not np.isnan(h_50_act) else 'N/A',
        delta=f'Anticipo di {round(h_50_sed - h_50_act, 1)} ore' if not np.isnan(h_50_sed) and not np.isnan(h_50_act) else None,
        delta_color='inverse'
    )
with m_col2:
    st.metric(
        label='Tempo per il 90% di Autofagia (Purificazione Profonda)',
        value=f'{round(h_90_act, 1)} ore' if not np.isnan(h_90_act) else 'N/A',
        delta=f'Anticipo di {round(h_90_sed - h_90_act, 1)} ore' if not np.isnan(h_90_sed) and not np.isnan(h_90_act) else None,
        delta_color='inverse'
    )

# --- SEZIONE 4: Tracker Real-Time (Ipotetico) ---
st.write('--- ')
st.subheader('📲 Simulatore Ipotetico: Autophagic Flux Tracker')
st.markdown('Regola i sensori istantanei per calcolare il tuo GKI (Glucose Ketone Index) e stimare il flusso autofagico simulato.')

tracker_col1, tracker_col2 = st.columns(2)
with tracker_col1:
    glicemia = st.slider('Glicemia Istantanea (mg/dL)', min_value=50, max_value=120, value=75, step=5)
with tracker_col2:
    chetoni = st.slider('Chetoni Istantanei (mmol/L)', min_value=0.1, max_value=6.0, value=1.5, step=0.1)

# Calcolo GKI e Indice Autofagico
gki_value = (glicemia / 18.016) / chetoni
active_hours_est = exertion * 1.5

def calculate_autophagic_flux_index(gki_val, act_hrs):
    if gki_val <= 0:
        return 100
    flux = (100 / (1 + 0.5 * gki_val)) + (act_hrs * 5)
    return min(100, max(0, flux))

flux_index_est = calculate_autophagic_flux_index(gki_value, active_hours_est)

# Visualizzazione Risultati Tracker
t_res1, t_res2 = st.columns(2)
with t_res1:
    st.metric(label='Indice di Flusso Autofagico Stimato', value=f'{round(flux_index_est, 1)} %')
with t_res2:
    st.metric(
        label='Indice GKI (Glucose Ketone Index)',
        value=f'{round(gki_value, 2)}',
        delta='Chetosi Terapeutica / Alta Autofagia' if gki_value < 1.0 else 'Chetosi Lieve / Moderata'
    )
