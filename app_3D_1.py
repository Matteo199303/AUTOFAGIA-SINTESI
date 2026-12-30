import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go

# Impostazioni di pagina avanzate per Streamlit Cloud
st.set_page_config(
    page_title="Autofagia & K-Performance HUD 3D",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizzato per ottimizzare l'interfaccia utente su schermi cloud
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
        color: #fafafa;
    }
    .stMetric {
        background-color: #1f2937;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #374151;
    }
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🧠 Autofagia & Fattore K: Real-Time HUD Model 3D")
st.write("""
Questo prototipo simula il calcolo biologico del **Fattore K di prestazione ottimale** in relazione al livello di
**Autofagia cellulare**, basandosi su 6 biosensori e parametri avanzati di efficienza vagale, sistemica e metabolica.
""")

# Sidebar per la configurazione dinamica e individuale dei parametri dei sensori
st.sidebar.header("⚙️ Configurazione Parametri Biosensori")

sudore = st.sidebar.slider(
    "1. Biosensori Sudore (Glucosio e Chetoni)",
    min_value=0.0, max_value=1.0, value=0.7, step=0.05,
    help="Valori alti indicano elevata presenza di chetoni e deplezione di glucosio localizzato (stimolo autofagico)."
)

interstiziale = st.sidebar.slider(
    "2. Lettura Liquido Interstiziale (Glucosio sistemico)",
    min_value=0.0, max_value=1.0, value=0.4, step=0.05,
    help="Livelli stabili o leggermente bassi (valori inferiori sullo slider) stimolano positivamente l'indice di transizione metabolica."
)

ottica = st.sidebar.slider(
    "3. Tecnologie Ottiche (Spettroscopia/Ossigenazione)",
    min_value=0.0, max_value=1.0, value=0.8, step=0.05,
    help="Misura il flusso sanguigno locale e l'efficienza della catena di trasporto degli elettroni."
)

hrv = st.sidebar.slider(
    "4. Monitoraggio HRV (RMSSD / Alta Frequenza)",
    min_value=0.0, max_value=1.0, value=0.75, step=0.05,
    help="Valuta l'efficienza del sistema nervoso autonomo. Un valore alto indica un ottimo recupero ed efficienza vagale."
)

microbiota = st.sidebar.slider(
    "5. Analisi del Microbiota (Varietà Batterica)",
    min_value=0.0, max_value=1.0, value=0.65, step=0.05,
    help="Valuta la varietà batterica che modula il segnale vagale ed energetico."
)

gki = st.sidebar.slider(
    "6. Rapporto Glucosio-Chetoni (GKI)",
    min_value=0.0, max_value=1.0, value=0.8, step=0.05,
    help="Un GKI ottimale (punteggio alto su questa scala) indica uno stato metabolico ideale per l'autofagia cellulare."
)

# --- Logica Matematica del Modello ---
def calcola_parametri(s_sud, s_int, s_ott, s_hrv, s_mic, s_gki):
    # Calcolo dell'autofagia basato sui pesi dei 6 biosensori
    # Nota: il glucosio interstiziale agisce inversamente (1.0 - s_int) rispetto all'attivazione dell'autofagia
    autofagia = 0.2 * s_sud + 0.15 * (1.0 - s_int) + 0.15 * s_ott + 0.15 * s_hrv + 0.15 * s_mic + 0.2 * s_gki
    autofagia = np.clip(autofagia, 0.1, 1.0)
    
    # Curva a U rovesciata per la prestazione ottimale K in base all'autofagia
    k_ottimale = 1.0 - 4.0 * (autofagia - 0.6)**2
    k_ottimale = np.clip(k_ottimale, 0.1, 1.0)
    return k_ottimale, autofagia

k_res, auto_res = calcola_parametri(sudore, interstiziale, ottica, hrv, microbiota, gki)

# Visualizzazione dei KPI in alto per un impatto visivo immediato
m1, m2, m3 = st.columns(3)
with m1:
    st.metric(label="Livello di Autofagia Stimato (Y)", value=f"{auto_res*100:.1f}%")
with m2:
    st.metric(label="Fattore K di Performance (Z)", value=f"{k_res:.2f}")
with m3:
    st.metric(label="Stato Connessione HUD", value="Connesso (IRID®)")

st.markdown("---")

# Layout a colonne per grafico e legenda esplicativa
col_grafico, col_legenda = st.columns([2, 1])

with col_legenda:
    st.subheader("📘 Guida alla Lettura 3D")
    
    st.markdown("""
    ### 🎨 Significato dei Colori (Scala Plasma)
    La superficie 3D utilizza una scala cromatica per rappresentare il **Fattore K di prestazione (Z)**:
    *   🟡 **Giallo / Arancione Chiaro (Picco)**: Rappresenta il massimo dell'efficienza metabolica ($K \approx 1.0$). Si ottiene quando l'autofagia si trova nel punto ottimale del **60% (0.6)**.
    *   🔴 **Viola / Rosso**: Livelli intermedi di efficienza. Indica una transizione o un inizio di affaticamento.
    *   🔵 **Blu Scuro (Basi)**: Zone di bassa prestazione ($K \approx 0.1$). Si verificano sia quando l'autofagia è troppo bassa ($<30\%$) sia quando è eccessiva ($>90\%$) portando a catabolismo muscolare.
    
    ### 💎 Lo Stato dell'Atleta (Marcatore Azzurro)
    Il diamante azzurro luminoso sul grafico rappresenta il posizionamento biologico dell'atleta in tempo reale:
    *   **Spostamento sull'Asse X (Verso Destra)**: Avviene quando aumenti i 5 parametri combinati (migliorando idratazione, HRV, microbiota e ossigenazione).
    *   **Spostamento sull'Asse Y (Verso l'Alto)**: Indica un aumento del livello di autofagia cellulare.
    *   **Spostamento sull'Asse Z (Altezza)**: Rappresenta la quota dinamica della prestazione corrente.
    """)

with col_grafico:
    # --- Creazione del Grafico Superficie 3D ---
    passi = 50
    indice_fisiologico = np.linspace(0.0, 1.0, passi)
    X_grid, Y_grid = np.meshgrid(indice_fisiologico, np.linspace(0.1, 1.0, passi))
    Z_K_grid = np.clip(1.0 - 4.0 * (Y_grid - 0.6)**2, 0.1, 1.0)

    fig_5d = go.Figure()
    fig_5d.add_trace(go.Surface(
        x=X_grid,
        y=Y_grid,
        z=Z_K_grid,
        colorscale='Plasma',
        colorbar=dict(title='Fattore K', thickness=15, len=0.6),
        name='Spazio dei Parametri'
    ))

    # Calcoliamo l'indice combinato corrente corretto (la media dei 5 parametri attuali dell'atleta)
    indice_corrente_combinato = (sudore + (1.0 - interstiziale) + ottica + hrv + microbiota) / 5.0

    # Tracciamo lo stato dell'atleta sulla superficie
    fig_5d.add_trace(go.Scatter3d(
        x=[indice_corrente_combinato],
        y=[auto_res],
        z=[k_res],
        mode='markers',
        marker=dict(size=14, color='cyan', symbol='diamond', line=dict(color='white', width=2)),
        name='Stato Atleta Corrente'
    ))

    fig_5d.update_layout(
        title='Mappa Dinamica 3D del Modello Fisiologico',
        scene=dict(
            xaxis=dict(title='5 Parametri Combinati (X)'),
            yaxis=dict(title='Autofagia (Y)'),
            zaxis=dict(title='Fattore K (Z)', range=[0, 1.1])
        ),
        height=600,
        margin=dict(l=0, r=0, b=0, t=40)
    )

    st.plotly_chart(fig_5d, use_container_width=True)

st.markdown("---")

# Sezione informativa dettagliata per i Parametri Fisiologici
st.subheader("🧬 Dettaglio Scientifico dei Parametri")
st.markdown("""
Ecco come ogni singolo parametro influenza il comportamento dell'HUD e lo stato metabolico dell'atleta:

*   **1. Sudore (Glucosio e Chetoni)**: Monitora localmente lo shift energetico. L'aumento dei chetoni e la deplezione del glucosio nel sudore indicano l'innesco dei meccanismi di sopravvivenza cellulare che stimolano l'autofagia.
*   **2. Liquido Interstiziale (Glucosio Sistemico)**: Misura il glucosio in circolo. Valori stabili o controllati (bassi indici sullo slider) indicano l'assenza di picchi insulinici, fattore abilitante primario per la clearance cellulare.
*   **3. Tecnologie Ottiche (Ossigenazione/Spettroscopia)**: Verificano la corretta ossigenazione e vascolarizzazione locale dei tessuti coinvolti nell'esercizio fisico, misurando l'attività della catena respiratoria mitocondriale.
*   **4. HRV (RMSSD - Tono Vagale)**: Indica la stabilità del sistema nervoso autonomo. Un valore alto di HRV riflette una forte attività parasimpatica, essenziale per orchestrare l'omeostasi cellulare e la rigenerazione associata all'autofagia.
*   **5. Microbiota Intestinale**: Rappresenta la diversità della flora batterica intestinale, deputata al rilascio di acidi grassi a catena corta (SCFA) che agiscono come molecole di segnalazione per l'attivazione vagale e la coordinazione metabolica.
*   **6. Rapporto Glucosio-Chetoni (GKI)**: È la metrica metabolica definitiva. Un valore ottimale (punteggio alto sullo slider) riflette un ambiente sistemico fortemente chetogenico, catalizzatore dell'autofagia macroautofagica sistemica.
""")
