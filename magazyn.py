import pandas as pd
import random


def generuj_towary(seed=42):
    """Generuje początkowe towary i ich ilości."""

    generator = random.Random(seed)

    nazwy = [
        "Paleta EUR",
        "Karton",
        "Folia stretch",
        "Taśma pakowa",
        "Pojemnik plastikowy",
        "Etykieta logistyczna",
        "Przekładka kartonowa",
        "Worek foliowy"
    ]

    liczby = [
        generator.randint(5, 50)
        for _ in nazwy
    ]

    df = pd.DataFrame({
        "nazwa": nazwy,
        "liczba": liczby
    })

    return df


def przyjecie(df, nazwa, n):
    """Dodaje towar lub zwiększa jego stan."""

    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("Ilość musi być dodatnią liczbą całkowitą.")

    nazwa = nazwa.strip()

    if not nazwa:
        raise ValueError("Nazwa towaru nie może być pusta.")

    nowy_df = df.copy()

    if nazwa in nowy_df["nazwa"].values:

        indeks = nowy_df.index[
            nowy_df["nazwa"] == nazwa
        ][0]

        nowy_df.at[indeks, "liczba"] += n

    else:

        nowy_towar = pd.DataFrame({
            "nazwa": [nazwa],
            "liczba": [n]
        })

        nowy_df = pd.concat(
            [nowy_df, nowy_towar],
            ignore_index=True
        )

    return nowy_df


def wydanie(df, nazwa, n):
    """Zmniejsza stan magazynowy towaru."""

    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("Ilość musi być dodatnią liczbą całkowitą.")

    nazwa = nazwa.strip()

    nowy_df = df.copy()

    if nazwa not in nowy_df["nazwa"].values:
        raise ValueError("Nie znaleziono takiego towaru w magazynie.")

    indeks = nowy_df.index[
        nowy_df["nazwa"] == nazwa
    ][0]

    if nowy_df.at[indeks, "liczba"] < n:
        raise ValueError(
            "Brak wystarczającej ilości towaru w magazynie."
        )

    nowy_df.at[indeks, "liczba"] -= n

    # Towar pozostaje w tabeli, nawet gdy jego stan wynosi 0.

    return nowy_df
