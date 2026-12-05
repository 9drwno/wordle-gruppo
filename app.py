
import streamlit as st
import random
from pathlib import Path

st.set_page_config(
    page_title="Wordle Personalizzato",
    page_icon="🟩",
    layout="centered"
)


# SFONDO PERSONALIZZATO

import base64

percorso_sfondo = Path(__file__).parent / "immagini" / "sfondo.png"

with open(percorso_sfondo, "rb") as file:
    immagine = base64.b64encode(file.read()).decode()

st.markdown(
    f"""
    <style>

    .stApp {{
        background-image: url("data:image/png;base64,{immagine}");
        background-size: cover;
        background-position: center top;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}

    /* Contenitore principale */
    .stMainBlockContainer {{
        background: rgba(10, 17, 31, 0.78);
        padding: 25px;
        border-radius: 18px;
    }}

    /* Titoli */
    h1, h2, h3, p, label {{
        color: white !important;
    }}

    </style>
    """,
    unsafe_allow_html=True
)

# ==================================
# CARICAMENTO PAROLE DA parole.txt
# ==================================

PERCORSO_PAROLE = Path(__file__).parent / "parole.txt"


def carica_parole():

    with open(PERCORSO_PAROLE, "r", encoding="utf-8-sig") as file:

        parole = [
            riga.strip().upper()
            for riga in file
            if riga.strip()
        ]

    # Elimina eventuali righe che non contengono solo lettere
    parole = [p for p in parole if p.isalpha()]

    if not parole:
        raise ValueError("Il file parole.txt è vuoto o non contiene parole valide!")

    # Controlla che tutte le parole abbiano la stessa lunghezza
    lunghezze = set(len(p) for p in parole)

    if len(lunghezze) != 1:
        raise ValueError(
            "Le parole nel file hanno lunghezze diverse. "
            "Inserisci parole tutte della stessa lunghezza."
        )

    return parole


# Carica la lista
try:
    parole_disponibili = carica_parole()

except FileNotFoundError:
    st.error("Non trovo il file parole.txt nella cartella di app.py!")
    st.stop()

except ValueError as errore:
    st.error(str(errore))
    st.stop()


# ==================================
# CONFRONTO DELLE LETTERE
# ==================================

def controlla_parola(tentativo, segreta):

    risultato = ["gray"] * len(segreta)
    rimanenti = {}

    # Prima individua le lettere nella posizione corretta
    for i in range(len(segreta)):

        if tentativo[i] == segreta[i]:
            risultato[i] = "green"

        else:
            lettera = segreta[i]
            rimanenti[lettera] = rimanenti.get(lettera, 0) + 1

    # Poi individua le lettere presenti ma nella posizione sbagliata
    for i in range(len(segreta)):

        if risultato[i] == "green":
            continue

        lettera = tentativo[i]

        if rimanenti.get(lettera, 0) > 0:
            risultato[i] = "yellow"
            rimanenti[lettera] -= 1

    return risultato


# ==================================
# NUOVA PARTITA
# ==================================

def nuova_partita():

    # Sceglie una parola esclusivamente dal file
    parole = carica_parole()

    st.session_state.parola = random.choice(parole)
    st.session_state.tentativi = []
    st.session_state.finito = False


# Se la parola salvata non è più presente nel file,
# oppure non esiste ancora una partita, ne crea una nuova.

if (
    "parola" not in st.session_state
    or st.session_state.parola not in parole_disponibili
):
    nuova_partita()


# ==================================
# INTERFACCIA
# ==================================

st.title("WORDLE DEL GRUPPO")
st.caption("Indovina la parola in sei tentativi!")

lunghezza = len(st.session_state.parola)


# Pulsante per iniziare una nuova partita

if st.button("Nuova partita"):
    nuova_partita()
    st.rerun()


# ==================================
# INSERIMENTO TENTATIVO
# ==================================

if not st.session_state.finito:

    with st.form("tentativo_form"):

        tentativo = st.text_input(
            "Inserisci la tua parola",
            max_chars=lunghezza
        ).strip().upper()

        invia = st.form_submit_button("Conferma")

        if invia:

            if len(tentativo) != lunghezza:
                st.warning(f"Inserisci {lunghezza} lettere.")

            elif not tentativo.isalpha():
                st.warning("Inserisci solo lettere.")

            elif len(st.session_state.tentativi) < 6:

                risultato = controlla_parola(
                    tentativo,
                    st.session_state.parola
                )

                st.session_state.tentativi.append(
                    (tentativo, risultato)
                )

                if tentativo == st.session_state.parola:
                    st.session_state.finito = True

                elif len(st.session_state.tentativi) == 6:
                    st.session_state.finito = True

                st.rerun()


# ==================================
# VISUALIZZAZIONE GRIGLIA
# ==================================


# ==================================
# VISUALIZZAZIONE GRIGLIA RESPONSIVE
# ==================================

colori = {
    "green": "#538D4E",
    "yellow": "#B59F3B",
    "gray": "#3A3A3C"
}

for tentativo, risultato in st.session_state.tentativi:

    caselle = ""

    for i in range(lunghezza):

        colore = colori[risultato[i]]

        caselle += f"""
        <div style="
            background-color: {colore};
            color: white;
            aspect-ratio: 1 / 1;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: clamp(16px, 5vw, 26px);
            font-weight: bold;
            border-radius: 5px;
            border: 2px solid #555;
            box-sizing: border-box;
        ">
            {tentativo[i]}
        </div>
        """

    st.markdown(
        f"""
        <div style="
            display: grid;
            grid-template-columns: repeat({lunghezza}, minmax(0, 1fr));
            gap: 5px;
            width: 100%;
            max-width: 360px;
            margin: 5px auto;
            box-sizing: border-box;
        ">
            {caselle}
        </div>
        """,
        unsafe_allow_html=True
    )



# ==================================
# RISULTATO
# ==================================

if st.session_state.finito:

    if st.session_state.tentativi[-1][0] == st.session_state.parola:

        st.success("Hai indovinato!")

    else:

        st.error(
            f"La parola era {st.session_state.parola}."
        )



