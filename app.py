import streamlit as st
from magazyn import generuj_towary, przyjecie, wydanie


st.set_page_config(
    page_title="System magazynowy",
    page_icon="📦",
    layout="centered"
)

st.title("📦 System zarządzania magazynem")
st.write("Prosta aplikacja do przyjmowania i wydawania towarów.")

# Dane generujemy tylko raz na sesję.
if "towary" not in st.session_state:
    st.session_state.towary = generuj_towary(seed=42)


st.subheader("Operacje magazynowe")

with st.form("formularz_magazynowy"):

    nazwa = st.text_input("Towar")

    ilosc = st.number_input(
        "Ilość",
        min_value=1,
        step=1,
        value=1
    )

    operacja = st.radio(
        "Rodzaj operacji",
        ["Przyjęcie", "Wydanie"]
    )

    zatwierdz = st.form_submit_button("Wykonaj operację")

    if zatwierdz:

        if not nazwa.strip():
            st.error("Wpisz nazwę towaru.")
        else:
            try:
                if operacja == "Przyjęcie":
                    st.session_state.towary = przyjecie(
                        st.session_state.towary,
                        nazwa.strip(),
                        int(ilosc)
                    )

                    st.success("Przyjęcie towaru zakończone.")

                elif operacja == "Wydanie":
                    st.session_state.towary = wydanie(
                        st.session_state.towary,
                        nazwa.strip(),
                        int(ilosc)
                    )

                    st.success("Wydanie towaru zakończone.")

            except ValueError as blad:
                st.error(str(blad))


st.subheader("Aktualny stan magazynu")

st.dataframe(
    st.session_state.towary,
    use_container_width=True,
    hide_index=True
)
