
import streamlit as st
import pandas as pd
from datetime import datetime

# --- KONFIGURACJA STRONY ---
st.set_page_config(page_title="System Magazynowy PRO", layout="wide")

# --- INICJALIZACJA DANYCH (ZAMIAST BAZY) ---
if 'magazyn' not in st.session_state:
    st.session_state.magazyn = []
if 'produkty' not in st.session_state:
    st.session_state.produkty = []

# --- NAWIGACJA ---
st.sidebar.title("🛠 Menu Zarządzania")
page = st.sidebar.radio("Przejdź do:", ["Dashboard", "Magazyn", "Katalog Produktów"])

# --- FUNKCJE POMOCNICZE ---
def dodaj_do_magazynu(nazwa, ilosc, cena, kategoria, vat):
    id_new = len(st.session_state.magazyn) + 1
    st.session_state.magazyn.append({
        "id": id_new,
        "nazwa": nazwa,
        "ilosc": ilosc,
        "cena_netto": cena,
        "cena_brutto": round(cena * (1 + vat/100), 2),
        "kategoria": kategoria,
        "vat": vat,
        "data_dodania": datetime.now().strftime("%Y-%m-%d %H:%M")
    })

def dodaj_produkt(nazwy_str, liczba, cena, kategoria):
    # Przetwarzanie ciągu znaków na listę (odpowiednik ARRAY)
    lista_nazw = [n.strip() for n in nazwy_str.split(",")]
    id_new = len(st.session_state.produkty) + 1
    st.session_state.produkty.append({
        "id": id_new,
        "nazwy": lista_nazw,
        "liczba": liczba,
        "cena": cena,
        "kategoria_id": kategoria
    })

# --- STRONA: DASHBOARD ---
if page == "Dashboard":
    st.title("📊 Statystyki Magazynowe")
    
    if st.session_state.magazyn:
        df_mag = pd.DataFrame(st.session_state.magazyn)
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Suma pozycji", len(df_mag))
        col2.metric("Łączna ilość sztuk", df_mag['ilosc'].sum())
        col3.metric("Wartość Netto", f"{round(sum(df_mag['ilosc'] * df_mag['cena_netto']), 2)} zł")
        col4.metric("Wartość Brutto", f"{round(sum(df_mag['ilosc'] * df_mag['cena_brutto']), 2)} zł")
        
        st.subheader("Podsumowanie kategorii")
        cat_dist = df_mag.groupby('kategoria')['ilosc'].sum()
        st.bar_chart(cat_dist)
    else:
        st.info("Magazyn jest pusty. Dodaj pierwsze przedmioty w zakładce Magazyn.")

# --- STRONA: MAGAZYN ---
elif page == "Magazyn":
    st.title("📦 Zarządzanie Magazynem")
    
    # Formularz dodawania
    with st.expander("➕ Dodaj nowy przedmiot do magazynu"):
        with st.form("form_magazyn"):
            c1, c2 = st.columns(2)
            nazwa = c1.text_input("Nazwa przedmiotu")
            kategoria = c2.selectbox("Kategoria", ["Elektronika", "Narzędzia", "Biuro", "Inne"])
            
            c3, c4, c5 = st.columns(3)
            ilosc = c3.number_input("Ilość", min_value=0, step=1)
            cena = c4.number_input("Cena Netto (zł)", min_value=0.0, format="%.2f")
            vat = c5.slider("Stawka VAT (%)", 0, 23, 23)
            
            submit = st.form_submit_button("Dodaj do bazy")
            if submit and nazwa:
                dodaj_do_magazynu(nazwa, ilosc, cena, kategoria, vat)
                st.success(f"Dodano: {nazwa}")

    # Tabela danych
    if st.session_state.magazyn:
        st.subheader("Aktualna zawartość")
        df = pd.DataFrame(st.session_state.magazyn)
        
        # Filtrowanie
        search = st.text_input("🔍 Szukaj po nazwie...")
        if search:
            df = df[df['nazwa'].str.contains(search, case=False)]
            
        st.dataframe(df, use_container_width=True)
        
        if st.button("Wyczyść magazyn"):
            st.session_state.magazyn = []
            st.rerun()

# --- STRONA: PRODUKTY ---
elif page == "Katalog Produktów":
    st.title("🏷 Katalog Produktów (ARRAY)")
    
    with st.form("form_produkty"):
        st.write("Tutaj możesz dodać produkt, który posiada wiele nazw (synonimów).")
        nazwy_input = st.text_input("Nazwy produktu (rozdzielone przecinkami)", placeholder="np. Laptop, Notebook, Komputer przenośny")
        
        c1, c2, c3 = st.columns(3)
        liczba = c1.number_input("Liczba", min_value=0)
        cena = c2.number_input("Cena bazowa", min_value=0.0)
        kat_id = c3.number_input("ID Kategorii", min_value=1)
        
        if st.form_submit_button("Zapisz produkt"):
            if nazwy_input:
                dodaj_produkt(nazwy_input, liczba, cena, kat_id)
                st.success("Produkt dodany!")

    if st.session_state.produkty:
        st.subheader("Lista produktów z tagami")
        for p in st.session_state.produkty:
            with st.container():
                cols = st.columns([1, 4, 2])
                cols[0].write(f"**ID: {p['id']}**")
                cols[1].write(f"Tagi: " + " ".join([f"`{n}`" for n in p['nazwy']]))
                cols[2].write(f"Ilość: {p['liczba']} | Cena: {p['cena']} zł")
                st.divider()
