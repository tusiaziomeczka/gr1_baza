
import streamlit as st
import pandas as pd

from magazyn import generuj_towary, przyjecie, wydanie


# --------------------------------------------------
# KONFIGURACJA STRONY
# --------------------------------------------------

st.set_page_config(
    page_title="System magazynowy",
    page_icon="📦",
    layout="wide"
)


# --------------------------------------------------
# NIEBIESKI WYGLĄD APLIKACJI
# --------------------------------------------------

st.markdown("""
<style>

/* Główne tło */
.stApp {
    background-color: #f3f7fc;
}

/* Nagłówki */
h1, h2, h3 {
    color: #123b70 !important;
}

/* Przyciski */
.stButton > button,
.stFormSubmitButton > button {
    background-color: #2563eb;
    color: white;
    border-radius: 8px;
    border: none;
    font-weight: bold;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background-color: #1d4ed8;
    color: white;
}

/* Pola formularza */
div[data-baseweb="input"] {
    border-radius: 8px;
}

/* Karty statystyk */
div[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #dbeafe;
    box-shadow: 0 2px 6px rgba(30, 64, 175, 0.06);
}

/* Podtytuły */
p {
    color: #334155;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# INICJALIZACJA DANYCH
# --------------------------------------------------

# Dane są generowane tylko raz na sesję.

if "towary" not in st.session_state:
    st.session_state.towary = generuj_towary(seed=42)


# --------------------------------------------------
# NAGŁÓWEK
# --------------------------------------------------

st.title("📦 SYSTEM MAGAZYNOWY")

st.write(
    "Panel zarządzania stanem magazynowym. "
    "Możesz przyjmować i wydawać towary oraz "
    "kontrolować aktualny stan zapasów."
)

st.divider()


# --------------------------------------------------
# STATYSTYKI MAGAZYNU
# --------------------------------------------------

towary = st.session_state.towary

liczba_sztuk = int(towary["liczba"].sum())

liczba_produktow = len(towary)

niski_stan = int(
    (towary["liczba"] < 10).sum()
)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="📦 Łączna liczba sztuk",
        value=liczba_sztuk
    )

with col2:
    st.metric(
        label="🗂️ Rodzaje produktów",
        value=liczba_produktow
    )

with col3:
    st.metric(
        label="⚠️ Niski stan magazynowy",
        value=niski_stan,
        delta="Wymaga uwagi" if niski_stan > 0 else "Wszystko w normie",
        delta_color="inverse"
    )


st.divider()


# --------------------------------------------------
# WYKRES STANU MAGAZYNU
# --------------------------------------------------

st.subheader("📊 Aktualny stan magazynu")

st.caption(
    "Wykres przedstawia liczbę sztuk każdego produktu."
)

# Przygotowanie danych do wykresu.
dane_wykresu = (
    st.session_state.towary
    .set_index("nazwa")["liczba"]
)

# Wykres aktualizuje się po każdej operacji.
st.bar_chart(
    dane_wykresu,
    color="#2563eb",
    height=350
)


st.divider()


# --------------------------------------------------
# FORMULARZ OPERACJI MAGAZYNOWYCH
# --------------------------------------------------

st.subheader("🔄 Operacje magazynowe")

col1, col2 = st.columns(2)

with col1:

    with st.form("formularz_przyjecia"):

        st.markdown("### 🟢 Przyjęcie towaru")

        nazwa_przyjecia = st.text_input(
            "Nazwa towaru",
            key="nazwa_przyjecia"
        )

        ilosc_przyjecia = st.number_input(
            "Ilość",
            min_value=1,
            step=1,
            value=1,
            key="ilosc_przyjecia"
        )

        przycisk_przyjecia = st.form_submit_button(
            "Dodaj towar",
            use_container_width=True
        )

        if przycisk_przyjecia:

            if not nazwa_przyjecia.strip():
                st.error("Wpisz nazwę towaru.")

            else:
                try:

                    st.session_state.towary = przyjecie(
                        st.session_state.towary,
                        nazwa_przyjecia,
                        int(ilosc_przyjecia)
                    )

                    st.success(
                        "Towar został przyjęty do magazynu!"
                    )

                except ValueError as blad:
                    st.error(str(blad))


with col2:

    with st.form("formularz_wydania"):

        st.markdown("### 🔴 Wydanie towaru")

        nazwa_wydania = st.text_input(
            "Nazwa towaru",
            key="nazwa_wydania"
        )

        ilosc_wydania = st.number_input(
            "Ilość",
            min_value=1,
            step=1,
            value=1,
            key="ilosc_wydania"
        )

        przycisk_wydania = st.form_submit_button(
            "Wydaj towar",
            use_container_width=True
        )

        if przycisk_wydania:

            if not nazwa_wydania.strip():
                st.error("Wpisz nazwę towaru.")

            else:
                try:

                    st.session_state.towary = wydanie(
                        st.session_state.towary,
                        nazwa_wydania,
                        int(ilosc_wydania)
                    )

                    st.success(
                        "Towar został wydany z magazynu!"
                    )

                except ValueError as blad:
                    st.error(str(blad))


st.divider()


# --------------------------------------------------
# TABELA STANU MAGAZYNU
# --------------------------------------------------

st.subheader("📋 Szczegółowy stan magazynowy")

st.caption(
    "Produkty z ilością poniżej 10 sztuk "
    "są oznaczone delikatnym czerwonym kolorem."
)

# Funkcja podświetlająca cały wiersz.
def koloruj_stan(wiersz):

    if wiersz["liczba"] < 10:
        return [
            "background-color: #ffe4e6; color: #9f1239;"
            for _ in wiersz
        ]

    return [
        "background-color: #ffffff; color: #1e3a5f;"
        for _ in wiersz
    ]


# Tworzenie tabeli z kolorowaniem.
tabela = (
    st.session_state.towary
    .style
    .apply(koloruj_stan, axis=1)
    .format({"liczba": "{:.0f}"})
)

st.dataframe(
    tabela,
    use_container_width=True,
    hide_index=True
)


# --------------------------------------------------
# OSTRZEŻENIA O NISKIM STANIE
# --------------------------------------------------

st.divider()

st.subheader("⚠️ Kontrola zapasów")

produkty_niskie = st.session_state.towary[
    st.session_state.towary["liczba"] < 10
]

if len(produkty_niskie) > 0:

    st.warning(
        "Niektóre produkty mają niski stan magazynowy. "
        "Warto zaplanować ich uzupełnienie."
    )

    for _, produkt in produkty_niskie.iterrows():

        st.write(
            f"🔴 **{produkt['nazwa']}** – "
            f"pozostało {produkt['liczba']} szt."
        )

else:

    st.success(
        "Wszystkie produkty mają odpowiedni stan magazynowy."
    )


# --------------------------------------------------
# STOPKA
# --------------------------------------------------

st.divider()

st.caption(
    "System magazynowy | Wersja 1.0 | "
    "Dane przechowywane w pamięci sesji."
)
