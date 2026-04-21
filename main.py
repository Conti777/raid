import customtkinter as ctk
import json
import os
import random
import threading
import google.generativeai as genai

# Konfiguracja silnika AI
genai.configure(api_key="WKLEIć") # Wklej tu swój klucz
def tlumacz_statystyke(nazwa_raw):
    if nazwa_raw is None: return "INNE"
    
    # 1. Tłumaczenie numeryczne (Dla plików z gry / HellHades)
    k_str = str(nazwa_raw).strip()
    if k_str == "1": return "HP"
    if k_str == "2": return "ATK"
    if k_str == "3": return "DEF"
    if k_str == "4": return "HP%"
    if k_str == "5": return "ATK%"
    if k_str == "6": return "DEF%"
    if k_str == "7": return "SPD"
    if k_str == "8": return "C.RATE"
    if k_str == "9": return "C.DMG"
    if k_str == "10": return "RES"
    if k_str == "11": return "ACC"

    # 2. Tłumaczenie tekstowe (Zabezpieczenie)
    k = k_str.upper()
    if "ACC" in k: return "ACC"
    if "SPD" in k or "SPEED" in k: return "SPD"
    if "RES" in k: return "RES"
    if "RATE" in k or "CHANCE" in k: return "C.RATE"
    if "DMG" in k or "DAMAGE" in k: return "C.DMG"
    if "HP" in k: return "HP%" if "%" in k else "HP"
    if "DEF" in k: return "DEF%" if "%" in k else "DEF"
    if "ATK" in k or "ATTACK" in k: return "ATK%" if "%" in k else "ATK"
    
    return "INNE"
model_ai = genai.GenerativeModel('gemini-2.5-flash') # Używamy szybkiego modelu do analizy

wszyscy_bohaterowie = []
wszystkie_artefakty = []

# ==========================================
# 1. MODUŁ DANYCH (ZAAWANSOWANY PARSER)
# ==========================================

# Słowniki do tłumaczenia surowych danych na tekst
MAPOWANIE_TYPOW = {1: "Weapon", 2: "Helmet", 3: "Shield", 4: "Gloves", 5: "Chest", 6: "Boots"}
MAPOWANIE_STATYSTYK = {
    1: "HP",
    2: "HP%",
    3: "ATK",
    4: "ATK%",
    5: "DEF",
    6: "DEF%",
    7: "SPD",
    8: "C.RATE",
    9: "C.DMG",
    10: "RES",
    11: "ACC"
}

MAPOWANIE_TYPOW = {
    1: "Weapon",
    2: "Helmet",
    3: "Shield",
    4: "Gloves",
    5: "Chest",
    6: "Boots",
    7: "Ring",
    8: "Amulet",
    9: "Banner"
}
MAPOWANIE_ZESTAWOW = {
    0: "Brak Zestawu", 1: "Life", 2: "Offense", 3: "Defense", 4: "Critical Rate", 
    5: "Accuracy", 6: "Speed", 7: "Resistance", 8: "Crit Damage", 9: "Lifesteal", 
    10: "Destroy", 11: "Retaliation", 12: "Fury", 13: "Curing", 14: "Reflex", 
    15: "Cursed", 16: "Toxic", 17: "Frost", 18: "Daze", 19: "Immunity", 
    20: "Avenging", 21: "Shield", 22: "Stalwart", 23: "Frenzy", 24: "Regeneration", 
    25: "Stun", 26: "Relentless", 27: "Savage", 28: "Destroy", 29: "Cruel", 
    30: "Immortal", 31: "Divine Life", 32: "Divine Offense", 33: "Divine Critical Rate", 
    34: "Divine Speed", 35: "Swift Parry", 36: "Deflection", 37: "Resilience", 
    38: "Perception", 39: "Fatal", 40: "Untouchable", 41: "Affinitybreaker", 
    42: "Frostbite", 43: "Bloodthirst", 44: "Guardian", 45: "Lethal", 46: "Bolster",
    47: "Defiant", 48: "Instinct", 49: "Blight", 50: "Bravado", 51: "Killstroke", 
    52: "Fortitude", 53: "Righteous", 54: "Supersonic", 55: "Merciless", 
    56: "Impulse", 57: "Zeal", 58: "Slayer", 59: "Ninjagaku", 60: "Pinpoint"
}
PROGI_BOSSOW = {
    "Clan Boss (UNM)": {"SPD": 190, "ACC": 230, "DEF": 3500, "opis": "Wymaga wysokiej obrony i precyzji."},
    "Smok (Dragon 25)": {"SPD": 170, "ACC": 200, "DEF": 2500, "opis": "Kluczowe jest ACC do nakładania trucizn."},
    "Pająk (Spider 25)": {"SPD": 200, "ACC": 220, "DEF": 2000, "opis": "Wymagana duża szybkość i kontrola tur."}
}
# --- SŁOWNIKI GRY RAID ---
MAPOWANIE_TYPOW = {
    1: "Broń", 2: "Hełm", 3: "Tarcza", 
    4: "Rękawice", 5: "Zbroja", 6: "Buty", 
    7: "Pierścień", 8: "Amulet", 9: "Sztandar"
}

MAPOWANIE_ZESTAWOW = {
    0: "Brak Zestawu", 1: "Life", 2: "Offense", 3: "Defense", 4: "Critical Rate", 
    5: "Accuracy", 6: "Speed", 7: "Resistance", 8: "Crit Damage", 9: "Lifesteal", 
    10: "Destroy", 11: "Retaliation", 12: "Fury", 13: "Curing", 14: "Reflex", 
    15: "Cursed", 16: "Toxic", 17: "Frost", 18: "Daze", 19: "Immunity", 
    20: "Avenging", 21: "Shield", 22: "Stalwart", 23: "Frenzy", 24: "Regeneration", 
    25: "Stun", 26: "Relentless", 27: "Savage", 28: "Destroy", 29: "Cruel", 
    30: "Immortal", 31: "Divine Life", 32: "Divine Offense", 33: "Divine Critical Rate", 
    34: "Divine Speed", 35: "Swift Parry", 36: "Deflection", 37: "Resilience", 
    38: "Perception", 39: "Fatal", 40: "Untouchable", 41: "Affinitybreaker", 
    42: "Frostbite", 43: "Bloodthirst", 44: "Guardian", 45: "Lethal", 46: "Bolster"
}   
# Uproszczona lista topowych postaci pod Clan Bossa (możesz tu potem dopisać swoich faworytów!)
TOP_CB_HEROES = ["Seeker", "Rathalos Blademaster", "Ninja", "Artak", "Kael", "Maneater", 
                 "Demytha", "Arbiter", "Frozen Banshee", "Fayne", "Whisper", "Vizier",
                 "Geomancer", "Gnut", "Valkyrie", "Armanz the Magnificent",
                 "Duchess Lilitu", "Fahrakin the Fat", "Skullcrusher", "Ninja", "Aox the Rememberer"]

def wczytaj_dane():
    global wszyscy_bohaterowie, wszystkie_artefakty
    sciezka_pliku = "artifacts.json" 
    
    if not os.path.exists(sciezka_pliku):
        label_status.configure(text="Błąd: Brak pliku artifacts.json!", text_color="red")
        return
        
    with open(sciezka_pliku, 'r', encoding='utf-8') as plik:
        dane = json.load(plik)
        
    # 1. BUDUJEMY ENCYKLOPEDIĘ POSTACI (Tłumacz z ID na Imię)
    encyklopedia_postaci = {}
    for typ in dane.get("heroTypes", []):
        encyklopedia_postaci[typ.get("id")] = typ.get("name", "Nieznany")
        
    # Wczytywanie list
    bohaterowie_plik = dane.get("heroes", dane.get("roster", []))
    artefakty_plik = dane.get("artifacts", [])
    
    wszyscy_bohaterowie.clear()
    wszystkie_artefakty.clear()

    # 2. TŁUMACZENIE BOHATERÓW Z TWOJEGO KONTA
    id_do_imienia = {} 
    for h in bohaterowie_plik:
        # Wyciągamy ID "gatunku" postaci, aby sprawdzić w encyklopedii (np. 1516 to Kael)
        typ_id = h.get("typeId", h.get("type", h.get("heroTypeId")))
        
        # Pobieramy imię z Encyklopedii (lub szukamy klasycznie, jeśli gra zapisuje to inaczej)
        imie = encyklopedia_postaci.get(typ_id, h.get("Name", h.get("name", "Nieznany")))
        
        hero_id = h.get("Id", h.get("id"))
        poziom = h.get("Level", h.get("level", 1))
        
        id_do_imienia[hero_id] = imie
        
        wszyscy_bohaterowie.append({
            "id": hero_id,
            "name": imie,
            "level": poziom,
            "tags": h.get("tags", []),
            "faction": "Nieznana",
            "base_stats": {"HP": 15000, "ATK": 1000, "DEF": 1000, "SPD": 100, "C.RATE": 15, "C.DMG": 50, "ACC": 0}
        })

    # --- Tłumaczenie Artefaktów ---
    # --- Tłumaczenie Artefaktów (Pancerna Wersja) ---
    # --- WCZYTYWANIE ARTEFAKTÓW (Z NAPRAWIONYM MAGAZYNEM) ---
    wszystkie_artefakty.clear()
    for art in artefakty_plik:
        sub_staty = {}
        
        # 1. Pobieranie sub-statów z uwzględnieniem cyfr
        subs = art.get("secondaryBonuses", art.get("SecondaryBonuses", []))
        for sub in subs:
            surowa_nazwa = sub.get("kindId", sub.get("KindId", sub.get("kind", "")))
            nazwa_sub = tlumacz_statystyke(surowa_nazwa)
            
            try: wartosc = float(sub.get("value", sub.get("Value", 0)))
            except: wartosc = 0.0
            
            is_abs = sub.get("isAbsolute", sub.get("IsAbsolute", False))
            if not is_abs and wartosc < 10: wartosc = wartosc * 100
            sub_staty[nazwa_sub] = wartosc

        # 2. Pobieranie statystyki głównej
        p_bonus = art.get("primaryBonus", art.get("PrimaryBonus", {}))
        surowy_main = p_bonus.get("kindId", p_bonus.get("KindId", p_bonus.get("kind", "")))
        main_stat_clean = tlumacz_statystyke(surowy_main)

        try: p_wartosc = float(p_bonus.get("value", p_bonus.get("Value", 0)))
        except: p_wartosc = 0.0
        
        p_is_abs = p_bonus.get("isAbsolute", p_bonus.get("IsAbsolute", False))
        if not p_is_abs and p_wartosc < 10: p_wartosc = p_wartosc * 100

        # 3. PRZYWRÓCENIE PIĘKNEGO MAGAZYNU (Zestawy i Typy)
        typ_id = art.get("kindId", art.get("KindId", art.get("kind", 0)))
        set_id = art.get("setKindId", art.get("SetKindId", art.get("set", 0)))
        
        nazwa_typu = str(typ_id)
        if 'MAPOWANIE_TYPOW' in globals(): 
            try: nazwa_typu = MAPOWANIE_TYPOW.get(int(typ_id), str(typ_id))
            except: pass
            
        nazwa_setu = str(set_id)
        if 'MAPOWANIE_ZESTAWOW' in globals(): 
            try: nazwa_setu = MAPOWANIE_ZESTAWOW.get(int(set_id), f"Nowy Set ({set_id})")
            except: pass

        wlasciciel_id = art.get("heroId", art.get("HeroId", 0))
        wlasciciel_imie = "W Magazynie"
        if 'id_do_imienia' in globals() and wlasciciel_id:
            wlasciciel_imie = id_do_imienia.get(wlasciciel_id, "W Magazynie")

        # 4. Zapis poprawnego przedmiotu
        wszystkie_artefakty.append({
            "id": art.get("id", art.get("Id", 0)),
            "set": nazwa_setu,        # Przywraca nazwy setów w UI
            "kind": nazwa_typu,       # Przywraca 'Broń', 'Kask' (Kluczowe dla algorytmu!)
            "level": art.get("level", art.get("Level", 0)),
            "main_stat": main_stat_clean,
            "value": p_wartosc,
            "sub_stats": sub_staty,
            "equipped_on": wlasciciel_imie
        })
        

# --- Aktualizacja Interfejsu ---
    # Pobieramy imiona, usuwamy duplikaty (set) i sortujemy alfabetycznie (sorted)
    imiona_unikalne = sorted(list(set([h["name"] for h in wszyscy_bohaterowie if h["name"] != "Nieznany"])))
    # Aktualizacja slotów w Kreatorze
    if 'combo_bohater_opt' in globals():
        combo_bohater_opt.configure(values=imiona_unikalne)
        label_status.configure(text=f"Sukces: {len(wszyscy_bohaterowie)} postaci w pamięci", text_color="green")

    if imiona_unikalne:
        combo_bohater_opt.configure(values=imiona_unikalne)
        combo_bohater_opt.set(imiona_unikalne[0])

    combo_frakcja.configure(values=["Wszystkie"])
    combo_frakcja.set("Wszystkie")

    filtruj_bohaterow()
    wyswietl_artefakty(wszystkie_artefakty)
    label_status.configure(text=f"Sukces: {len(wszyscy_bohaterowie)} postaci, {len(wszystkie_artefakty)} itemów", text_color="green") 
    # 1. Ustawiamy suwak na 60 lvl, żeby interfejs nie musiał rysować setek 'śmieci'
    slider_poziom.set(60)
    label_suwak.configure(text="Minimalny poziom: 60")
    
    # 2. Odpalamy filtrowanie - teraz narysuje tylko elitę, co potrwa ułamek sekundy
    filtruj_bohaterow()
    
    # 3. Informujemy o sukcesie (całość danych jest w tle, ale GUI jest lekkie)
    label_status.configure(text=f"Błyskawiczny start: {len(wszyscy_bohaterowie)} w pamięci", text_color="green")   
# ==========================================
# 2. MODUŁ BOHATERÓW I EKWIPUNKU (LISTY)
# ==========================================
def filtruj_bohaterow():
    szukane_imie = entry_szukaj.get().lower()
    wybrana_frakcja = combo_frakcja.get()
    
    # --- NOWE KONTROLKI Z INTERFEJSU ---
    min_poziom = slider_poziom.get() 
    tylko_max = check_max.get()

    przefiltrowani = []
    for h in wszyscy_bohaterowie:
        if szukane_imie not in h["name"].lower(): continue
        if wybrana_frakcja != "Wszystkie" and h.get("faction") != wybrana_frakcja: continue
        
        # Nowa logika: odrzucamy jeśli poziom jest niższy niż suwak LUB jeśli zaznaczono "Tylko Wymaksowani", a postać ma < 60
        if h.get("level", 0) < min_poziom or (tylko_max == 1 and h.get("level", 0) < 60): 
            continue
            
        przefiltrowani.append(h)

    for w in ramka_bohaterow.winfo_children(): w.destroy()
    
    # ZABEZPIECZENIE: Wyświetlamy max 100 pierwszych, żeby nie zwiesić aplikacji
    limit = min(len(przefiltrowani), 100)
    for i in range(limit):
        h = przefiltrowani[i]
        ctk.CTkLabel(ramka_bohaterow, text=h['name'], font=ctk.CTkFont(weight="bold")).grid(row=i, column=0, padx=10, pady=2, sticky="w")
        ctk.CTkLabel(ramka_bohaterow, text=f"Lvl: {h['level']}").grid(row=i, column=1, padx=10, pady=2)
        ctk.CTkLabel(ramka_bohaterow, text=h.get('faction', '')).grid(row=i, column=2, padx=10, pady=2, sticky="e")

def wyswietl_artefakty(lista, wymus_wyswietlanie=False):
    # Najpierw czyścimy ekran
    for w in ramka_artefaktow.winfo_children(): w.destroy()
    
    # Zabezpieczenie: jeśli ładujemy całą bazę (3500+ itemów) i nie kliknęliśmy wymuszenia
    if len(lista) > 300 and not wymus_wyswietlanie:
        ctk.CTkLabel(ramka_artefaktow, 
                     text="⚠️ Masz potężną bazę przedmiotów.\nRysowanie tysięcy elementów na raz może zaciąć komputer.\nKalkulator w tle ma do nich dostęp, ale tu wyświetlimy próbkę.",
                     text_color="orange").grid(row=0, column=0, columnspan=3, pady=20)
        
        btn_force = ctk.CTkButton(ramka_artefaktow, text="Pokaż pierwsze 100 sztuk", 
                                  command=lambda: wyswietl_artefakty(lista[:100], wymus_wyswietlanie=True))
        btn_force.grid(row=1, column=0, columnspan=3, pady=10)
        return

    # --- RYSOWANIE ŁADNEJ TABELI ---
    # 1. Nagłówki tabeli (pogrubione)
    ctk.CTkLabel(ramka_artefaktow, text="Zestaw (Set)", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=20, pady=(5, 15), sticky="w")
    ctk.CTkLabel(ramka_artefaktow, text="Typ", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, padx=20, pady=(5, 15))
    ctk.CTkLabel(ramka_artefaktow, text="Lokalizacja", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, padx=20, pady=(5, 15), sticky="e")

    # 2. Rysowanie poszczególnych przedmiotów
    for i, a in enumerate(lista):
        rzad = i + 1 # Zaczynamy od 1, bo w zerze są nagłówki
        
        zestaw = a.get('set', 'Nieznany')
        typ = a.get('kind', 'Nieznany')
        kto_nosi = a.get('equipped_on')
        
        # Logika kolorów: nałożone na biało, wolne na szaro
        tekst_lokalizacji = kto_nosi if kto_nosi else "W Magazynie"
        kolor_tekstu = "white" if kto_nosi else "gray"

        ctk.CTkLabel(ramka_artefaktow, text=zestaw).grid(row=rzad, column=0, padx=20, pady=2, sticky="w")
        ctk.CTkLabel(ramka_artefaktow, text=typ).grid(row=rzad, column=1, padx=20, pady=2)
        ctk.CTkLabel(ramka_artefaktow, text=tekst_lokalizacji, text_color=kolor_tekstu).grid(row=rzad, column=2, padx=20, pady=2, sticky="e")

# ==========================================
# 3. MODUŁ BUDOWANIA DRUŻYNY
# ==========================================
def zbuduj_druzyne():
    boss = combo_boss_druzyna.get()
    if not wszyscy_bohaterowie: return

    wymagania = {
        "Spider": ["AoE HP Burn", "Turn Meter Control", "Turn Meter Control", "Enemy MAX HP", "Revive"],
        "Clan Boss": ["Decrease ATK", "Decrease DEF", "Block Damage", "Ally Attack", "HP Burn"]
    }
    
    role = wymagania.get(boss, [])
    druzyna = []
    zablokowani = []

    for rola in role:
        znaleziony = False
        for h in wszyscy_bohaterowie:
            if rola in h.get("tags", []) and h["name"] not in zablokowani:
                druzyna.append({"rola": rola, "bohater": h["name"]})
                zablokowani.append(h["name"])
                znaleziony = True
                break
        if not znaleziony:
            druzyna.append({"rola": rola, "bohater": "BRAKUJE BOHATERA"})

    raport = f"--- DRUŻYNA NA: {boss.upper()} ---\n\n"
    for slot in druzyna:
        raport += f"[{slot['rola']}] -> {slot['bohater']}\n"

    label_wynik_druzyna.configure(text=raport)

# ==========================================
# 4. MODUŁ OPTYMALIZATORA (WAGI + DELTY)
# ==========================================
def kalkuluj_statystyki(baza, lista_przedmiotow):
    wynik = baza.copy()
    for stat in ["HP", "ATK", "DEF", "SPD", "C.RATE", "C.DMG", "ACC"]:
        if stat not in wynik: wynik[stat] = 0

    for art in lista_przedmiotow:
        if not art: continue
        k_glowny = art.get("main_stat", "").replace("%", "")
        if k_glowny in wynik: wynik[k_glowny] += art.get("value", 0)
        
        for s_stat, s_wartosc in art.get("sub_stats", {}).items():
            k_sub = s_stat.replace("%", "")
            if k_sub in wynik: wynik[k_sub] += s_wartosc
    return wynik

def ocen_przedmiot(art, wagi):
    punkty = art.get("value", 0) * wagi.get(art.get("main_stat"), 0.1)
    for s, v in art.get("sub_stats", {}).items(): punkty += v * wagi.get(s, 0.1)
    return punkty

def optymalizuj_ekwipunek():
    bohater_nazwa = combo_bohater_opt.get()
    dane_bohatera = next((h for h in wszyscy_bohaterowie if h["name"] == bohater_nazwa), None)
    if not dane_bohatera: return

    # Wagi DPS (przykład uniwersalny)
    wagi = {"SPD": 2.5, "ATK": 2.0, "C.RATE": 3.0, "C.DMG": 3.0, "ATK%": 2.5}
    
    obecny_ekwipunek = [art for art in wszystkie_artefakty if art.get("equipped_on") == bohater_nazwa]
    baza = dane_bohatera.get("base_stats", {"HP": 15000, "ATK": 1000, "DEF": 1000, "SPD": 100, "C.RATE": 15, "C.DMG": 50, "ACC": 0})
    staty_obecne = kalkuluj_statystyki(baza, obecny_ekwipunek)

    nowy_build = {"Weapon": None, "Helmet": None, "Shield": None, "Gloves": None, "Chest": None, "Boots": None}
    punkty_slot = {s: -1 for s in nowy_build.keys()}

    for art in wszystkie_artefakty:
        if art.get("equipped_on") not in [None, bohater_nazwa]: continue
        typ = art.get("kind")
        if typ not in nowy_build: continue
        
        pkt = ocen_przedmiot(art, wagi)
        if pkt > punkty_slot[typ]:
            punkty_slot[typ] = pkt
            nowy_build[typ] = art

    staty_nowe = kalkuluj_statystyki(baza, list(nowy_build.values()))

    # Raport z deltami
    raport = f"--- OPTYMALIZACJA: {bohater_nazwa} ---\n\n"
    raport += f"{'Statystyka':<10} | {'Obecnie':<10} | {'Nowe':<10} | {'Różnica'}\n"
    raport += "-"*50 + "\n"
    
    for k in ["HP", "ATK", "DEF", "SPD", "C.RATE", "C.DMG", "ACC"]:
        ob = staty_obecne.get(k, 0)
        nw = staty_nowe.get(k, 0)
        roznica = nw - ob
        znak = "+" if roznica > 0 else ""
        raport += f"{k:<10} | {ob:<10} | {nw:<10} | {znak}{roznica}\n"

    raport += "\nZMIANY:\n"
    for slot, art in nowy_build.items():
        if art: raport += f"[{slot}] {art['set']} (Siła: {punkty_slot[slot]:.1f})\n"
        
    label_wynik_opt.configure(text=raport)


# ==========================================
# 3. NOWOCZESNY INTERFEJS GRAFICZNY (GUI)
# ==========================================
ctk.set_appearance_mode("Dark")  # Wymuszamy piękny, ciemny motyw
ctk.set_default_color_theme("blue")  # Niebieskie akcenty

app = ctk.CTk()
app.title("Raid Optimizer PRO ⚡")
app.geometry("1100x700") # Zwiększamy okno, bo mamy co pokazywać!

# --- PASEK BOCZNY (SIDEBAR) ---
sidebar = ctk.CTkFrame(app, width=220, corner_radius=0)
sidebar.pack(side="left", fill="y")

logo_label = ctk.CTkLabel(sidebar, text="🐉 RAID PRO", font=ctk.CTkFont(size=24, weight="bold"))
logo_label.pack(pady=30)

btn_sync = ctk.CTkButton(sidebar, text="🔄 Synchronizuj dane", command=wczytaj_dane, 
                         height=40, font=ctk.CTkFont(weight="bold"), 
                         fg_color="#2E8B57", hover_color="#1E5E3A") # Ciemnozielony przycisk
btn_sync.pack(pady=10, padx=20, fill="x")

label_status = ctk.CTkLabel(sidebar, text="Brak synchronizacji", text_color="gray")
label_status.pack(pady=(0, 20))

# Nowość: Wyszukiwarka z zaokrąglonymi rogami
entry_szukaj = ctk.CTkEntry(sidebar, placeholder_text="🔍 Szukaj bohatera...")
entry_szukaj.pack(pady=10, padx=20, fill="x")

# Nowość: Slider (Suwak) do filtrowania poziomu!
label_suwak = ctk.CTkLabel(sidebar, text="Minimalny poziom: 1", text_color="lightgray")
label_suwak.pack(pady=(20, 0))

def aktualizuj_suwak(wartosc):
    label_suwak.configure(text=f"Minimalny poziom: {int(wartosc)}")
    filtruj_bohaterow() # Odświeża listę na żywo podczas przesuwania!

slider_poziom = ctk.CTkSlider(sidebar, from_=1, to=60, number_of_steps=59, command=aktualizuj_suwak)
slider_poziom.set(1)
slider_poziom.pack(pady=10, padx=20, fill="x")

# Nowość: Przełącznik (Switch) zamiast nudnego Checkboxa
check_max = ctk.CTkSwitch(sidebar, text="Tylko Wymaksowani", command=filtruj_bohaterow)
check_max.pack(pady=20, padx=20, anchor="w")


# --- GŁÓWNY PANEL (ZAKŁADKI) ---
zakladki = ctk.CTkTabview(app, corner_radius=15)
zakladki.pack(side="right", fill="both", expand=True, padx=20, pady=20)

tab_bohaterowie = zakladki.add("⚔️ Bohaterowie")
tab_magazyn = zakladki.add("🛡️ Magazyn")
tab_kreator = zakladki.add("👥 Kreator Drużyny")
tab_optymalizator = zakladki.add("⚙️ Optymalizator")

# --- Zawartość: Bohaterowie ---
# Używamy ScrollableFrame, aby można było gładko przewijać kółkiem myszy
ramka_bohaterow = ctk.CTkScrollableFrame(tab_bohaterowie, fg_color="transparent")
ramka_bohaterow.pack(fill="both", expand=True, padx=10, pady=10)

# --- Zawartość: Magazyn ---
ramka_artefaktow = ctk.CTkScrollableFrame(tab_magazyn, fg_color="transparent")
ramka_artefaktow.pack(fill="both", expand=True, padx=10, pady=10)

# --- Zawartość: # --- Zawartość: Kreator Drużyny ---

# 1. Nagłówek i Wybór Bossa
header_kreator = ctk.CTkFrame(tab_kreator, fg_color="transparent")
header_kreator.pack(fill="x", padx=20, pady=10)

ctk.CTkLabel(header_kreator, text="Cel wyprawy:", font=ctk.CTkFont(size=14)).pack(side="left", padx=10)
combo_boss = ctk.CTkComboBox(header_kreator, values=["Clan Boss (UNM)", "Smok (Dragon 25)", "Pająk (Spider 25)"], width=200)
combo_boss.pack(side="left", padx=10)

# 2. PANEL STEROWANIA (PRZYCISKI)
panel_przyciskow = ctk.CTkFrame(tab_kreator, fg_color="transparent")
panel_przyciskow.pack(fill="x", padx=20, pady=10)

def zapytaj_ai_o_sklad(boss, imiona, wyniki_gear):
    # 1. Tworzymy nowe, wyskakujące okienko na raport
    okno_ai = ctk.CTkToplevel()
    okno_ai.title("🧠 Raport Taktyczny AI")
    okno_ai.geometry("600x500")
    okno_ai.attributes('-topmost', True) # Zawsze na wierzchu

    ctk.CTkLabel(okno_ai, text=f"Analiza składu na: {boss}", font=ctk.CTkFont(size=16, weight="bold"), text_color="#3BB9FF").pack(pady=10)
    
    textbox = ctk.CTkTextbox(okno_ai, width=560, height=400, wrap="word", font=ctk.CTkFont(size=13))
    textbox.pack(pady=10, padx=20)
    textbox.insert("0.0", "Trwa łączenie z serwerami Gemini...\nAnalizowanie mnożników, synergii i statystyk...\n\nProszę czekać (zwykle 3-5 sekund) ⏳")
    textbox.configure(state="disabled")

    # 2. Budujemy treść zapytania (Prompt) dla mnie
    prompt = f"Jesteś ekspertem w grze Raid: Shadow Legends. Oceń ten skład na bossa: {boss}.\n\nBohaterowie i ich wyliczone statystyki z konta gracza:\n"
    for imie in imiona:
        s = wyniki_gear.get(imie, {}).get("staty", {})
        prompt += f"- {imie} | SPD: {int(s.get('SPD', 0))}, ACC: {int(s.get('ACC', 0))}, ATK: {int(s.get('ATK', 0))}, DEF: {int(s.get('DEF', 0))}\n"
    
    prompt += "\nProszę, odpowiedz w 3 punktach:\n1. Szacowane obrażenia (podaj orientacyjny wynik w milionach, zakładając pełne masteries).\n2. Synergia i Speed Tune (czy to zadziała?).\n3. Największa słabość tego zestawienia (kogo boss zabije pierwszego lub czego brakuje)."

    # 3. Wątek w tle (Threading) - dzięki temu Twoja główna aplikacja nie "zamarznie" na czas czekania na moją odpowiedź!
    def watek_ai():
        try:
            response = model_ai.generate_content(prompt)
            # Gdy odpowiedź przyjdzie, aktualizujemy pole tekstowe
            textbox.configure(state="normal")
            textbox.delete("0.0", "end")
            textbox.insert("0.0", response.text)
            textbox.configure(state="disabled")
        except Exception as e:
            textbox.configure(state="normal")
            textbox.delete("0.0", "end")
            textbox.insert("0.0", f"Błąd połączenia z API: {str(e)}\n\nSprawdź swój klucz API i połączenie z internetem.")
            textbox.configure(state="disabled")

    # Odpalamy pobieranie danych w tle
    threading.Thread(target=watek_ai, daemon=True).start()

def dobierz_top_sklady():
    boss = combo_boss.get()
    
    elita = [h for h in wszyscy_bohaterowie if h['level'] == 60]
    
    for w in wynik_druzyny.winfo_children():
        if w != label_analiza: w.destroy()

    if len(elita) < 5:
        ctk.CTkLabel(wynik_druzyny, text="⚠️ Potrzeba min. 5 postaci na 60 lvl!").pack(pady=20)
        return

    label_analiza.configure(text=f"⭐ ZAAWANSOWANA OPTYMALIZACJA (Artefaktów: {len(wszystkie_artefakty)})", text_color="#00FF7F")

    # Twój idealny skład zapisany na twardo
    twoj_sklad = ["Duchess Lilitu", "Fahrakin the Fat", "Skullcrusher", "Ninja", "Aox the Rememberer"]

    for nr in range(1, 4): # Pokazujemy 3 propozycje
        import random
        
        if nr == 1:
            # W strategii #1 zawsze używamy Twojego składu
            imiona = twoj_sklad
        else:
            # W strategiach 2 i 3 losujemy inne postacie na próbę
            imiona = [h['name'] for h in random.sample(elita, 5)] if len(elita)>=5 else []
            
        if not imiona: continue

        wyniki_gear = zoptymalizuj_ekwipunek_druzyny(imiona, boss)
        
        karta = ctk.CTkFrame(wynik_druzyny, fg_color="#333333", corner_radius=12)
        karta.pack(fill="x", pady=10, padx=10)
        
        # Oznaczamy pierwszy skład jako Twój Główny
        tytul = "STRATEGIA #1 (TWÓJ GŁÓWNY SKŁAD)" if nr == 1 else f"STRATEGIA #{nr} (ALTERNATYWA)"
        ctk.CTkLabel(karta, text=tytul, font=ctk.CTkFont(weight="bold", size=14)).pack(pady=5)
        
        ok_count = 0
        prog_acc = PROGI_BOSSOW.get(boss, {"ACC": 0}).get("ACC", 200)
        prog_spd = PROGI_BOSSOW.get(boss, {"SPD": 0}).get("SPD", 170)

        for imie in imiona:
            stats = wyniki_gear.get(imie, {}).get("staty", {})
            acc = stats.get("ACC", 0)
            spd = stats.get("SPD", 0)
            
            # Wymagania Bossów
            if acc >= (prog_acc * 0.85) and spd >= (prog_spd * 0.85):
                ok_count += 1
            
            kolor = "#00FF7F" if (acc >= prog_acc and spd >= prog_spd) else ("orange" if acc >= prog_acc*0.7 else "#FF4500")
            txt_h = f"• {imie.ljust(18)} | SPD: {int(spd)}/{prog_spd} | ACC: {int(acc)}/{prog_acc}"
            ctk.CTkLabel(karta, text=txt_h, text_color=kolor, font=ctk.CTkFont(family="Courier", size=12)).pack(anchor="w", padx=20)

        szansa = int((ok_count / 5) * 100)
        kolor_szansy = "#2E8B57" if szansa > 70 else ("#B8860B" if szansa >= 40 else "#8B0000")
        ctk.CTkLabel(karta, text=f"Gotowość Surowych Statystyk: {szansa}%", 
                     text_color="white", fg_color=kolor_szansy, corner_radius=5).pack(pady=(10, 5), padx=20, fill="x")

        # --- PRZYCISK AI ---
        btn_ai = ctk.CTkButton(karta, text="🤖 Poproś AI o analizę synergii i obrażeń", 
                               fg_color="#005A9C", hover_color="#004170",
                               command=lambda b=boss, i=imiona, w=wyniki_gear: zapytaj_ai_o_sklad(b, i, w))
        btn_ai.pack(pady=(0, 10))

# Przycisk magiczny
btn_auto = ctk.CTkButton(panel_przyciskow, text="🪄 AUTOMATYCZNIE DOBIERZ SKŁADY", 
                         height=45, fg_color="#8A2BE2", hover_color="#5D3FD3",
                         command=dobierz_top_sklady)
btn_auto.pack(fill="x", padx=10)

# 3. MIEJSCE NA WYNIKI (SCROLLOWANE)
wynik_druzyny = ctk.CTkScrollableFrame(tab_kreator, fg_color="#1e1e1e", corner_radius=15)
wynik_druzyny.pack(fill="both", expand=True, padx=20, pady=10)

label_analiza = ctk.CTkLabel(wynik_druzyny, text="Kliknij fioletowy przycisk, aby program przeanalizował Twoich bohaterów", 
                             font=ctk.CTkFont(size=13, slant="italic"), text_color="gray")
label_analiza.pack(pady=20)

# Opcjonalnie: Zostawiamy listę slotów na samym dole, jeśli jednak chciałbyś coś zmienić ręcznie
# (ale ukrywamy je w małej zwijanej ramce, żeby nie zajmowały miejsca)
# sloty_combos = [] # Definicja dla kompatybilności, jeśli jej potrzebujesz

def analizuj_druzyne():
    boss = combo_boss.get()
    wybrane_imiona = [cb.get() for cb in sloty_combos]
    
    # Czyszczenie ramki
    for w in wynik_druzyny.winfo_children():
        if isinstance(w, ctk.CTkLabel) and w != label_analiza: w.destroy()

    label_analiza.configure(text=f"⚙️ OPTYMALIZACJA W TOKU: {boss}...", text_color="yellow")
    app.update() # Odświeżamy GUI, żeby użytkownik widział, że coś się dzieje

    # Odpalamy nasz silnik optymalizacji
    wyniki = zoptymalizuj_ekwipunek_druzyny(wybrane_imiona, boss)
    progi = PROGI_BOSSOW.get(boss)

    label_analiza.configure(text=f"✅ WYNIK OPTYMALIZACJI DLA: {boss}", text_color="#00FF7F")

    for imie, dane in wyniki.items():
        s = dane['staty']
        cel = dane['cel']
        
        # Sprawdzanie czy spełnia progi bossa
        status_color = "#00FF7F" # Zielony
        if cel == "ACC" and s['ACC'] < progi['ACC']: status_color = "#FF4500" # Czerwony
        if cel == "SPD" and s['SPD'] < progi['SPD']: status_color = "#FF4500"

        # Budujemy ładny tekst raportu
        txt = f"👤 {imie.ljust(15)} | Cel: {cel.ljust(4)} | SPD: {int(s['SPD'])} | ACC: {int(s['ACC'])} | ATK: {int(s['ATK'])}"
        ctk.CTkLabel(wynik_druzyny, text=txt, text_color=status_color, 
                     font=ctk.CTkFont(family="Courier", size=13, weight="bold")).pack(anchor="w", padx=20, pady=2)
    
    ctk.CTkLabel(wynik_druzyny, text="--- Legenda: Pomarańczowy kolor oznacza niespełnienie progu bossa ---", 
                 text_color="gray", font=ctk.CTkFont(size=10)).pack(pady=10)

btn_analiza = ctk.CTkButton(tab_kreator, text="🛡️ SPRAWDŹ SZANSĘ NA WYGRANĄ", height=40, 
                            fg_color="#2E8B57", hover_color="#1E5E3A", command=analizuj_druzyne)
btn_analiza.pack(pady=10)

# --- Zawartość: Optymalizator ---
opt_tytul = ctk.CTkLabel(tab_optymalizator, text="Wybierz cel do optymalizacji", font=ctk.CTkFont(size=18, weight="bold"))
opt_tytul.pack(pady=(10, 5))

# --- NOWOŚĆ: Inteligentna wyszukiwarka ---
entry_szukaj_opt = ctk.CTkEntry(tab_optymalizator, placeholder_text="🔍 Wpisz imię (np. Kael)...", width=250)
entry_szukaj_opt.pack(pady=5)

combo_bohater_opt = ctk.CTkComboBox(tab_optymalizator, values=["--- Wybierz Bohatera ---"], width=250)
combo_bohater_opt.pack(pady=5)

def filtruj_liste_optymalizatora(event):
    wpisane = entry_szukaj_opt.get().lower()
    # Pobieramy unikalne imiona
    unikalne = sorted(list(set([h["name"] for h in wszyscy_bohaterowie if h["name"] != "Nieznany"])))
    
    # Wyłapujemy tylko te, które pasują do wpisanego tekstu
    pasujace = [imie for imie in unikalne if wpisane in imie.lower()]
    
    # Odświeżamy listę rozwijaną w locie
    if pasujace:
        combo_bohater_opt.configure(values=pasujace)
        combo_bohater_opt.set(pasujace[0])
    else:
        combo_bohater_opt.configure(values=["--- Brak wyników ---"])
        combo_bohater_opt.set("--- Brak wyników ---")

# Przypinamy akcję: każde puszczenie klawisza odświeża listę
entry_szukaj_opt.bind("<KeyRelease>", filtruj_liste_optymalizatora)

# --- TEGO CI BRAKUJE (Wklej to tutaj!) ---
combo_cel = ctk.CTkComboBox(tab_optymalizator, values=["Wymaksuj Szybkość (SPD)", "Wymaksuj Punkty Życia (HP)", "Wymaksuj Atak (ATK)"], width=250)
combo_cel.pack(pady=5)
# ----------------------------------------

ramka_wynikow = ctk.CTkScrollableFrame(tab_optymalizator, fg_color="#2b2b2b")
ramka_wynikow.pack(fill="both", expand=True, padx=20, pady=15)
# Słownik bonusów (możesz go rozbudowywać)
BONUSY_ZESTAWOW = {
    "Speed": {"stat": "SPD", "bonus": 0.12, "sztuk": 2}, # 12% od bazy
    "Critical Rate": {"stat": "C.RATE", "bonus": 12, "sztuk": 2},
    "Savage": {"stat": "IGNORE_DEF", "bonus": 25, "sztuk": 4},
    "Perception": {"stat": "ACC", "bonus": 40, "sztuk": 2, "extra_spd": 5},
    "Life": {"stat": "HP%", "bonus": 15, "sztuk": 2}
}

def oblicz_bonusy_zestawow(lista_wybranych):
    licznik = {}
    total_bonus = {"SPD": 0, "HP": 0, "ATK": 0, "C.RATE": 0, "ACC": 0}
    
    # Liczymy ile mamy sztuk każdego zestawu
    for art in lista_wybranych:
        s = art['set']
        licznik[s] = licznik.get(s, 0) + 1
        
    # Sprawdzamy czy przysługuje bonus
    for nazwa_setu, ilosc in licznik.items():
        if nazwa_setu in BONUSY_ZESTAWOW:
            b = BONUSY_ZESTAWOW[nazwa_setu]
            ile_razy = ilosc // b['sztuk']
            if ile_razy > 0:
                klucz = b['stat']
                # Jeśli to bonus procentowy, dodajemy go (uproszczenie)
                if klucz in total_bonus:
                    total_bonus[klucz] += b['bonus'] * ile_razy
                if "extra_spd" in b:
                    total_bonus["SPD"] += b['extra_spd'] * ile_razy
                    
    return total_bonus

def tlumacz_statystyke(nazwa_raw):
    if not nazwa_raw: return "INNE"
    k = str(nazwa_raw).upper()
    if "ACC" in k: return "ACC"
    if "SPD" in k or "SPEED" in k: return "SPD"
    if "RES" in k: return "RES"
    if "RATE" in k or "CHANCE" in k: return "C.RATE"
    if "DMG" in k or "DAMAGE" in k: return "C.DMG"
    if "HP" in k: return "HP%" if "%" in k else "HP"
    if "DEF" in k: return "DEF%" if "%" in k else "DEF"
    if "ATK" in k or "ATTACK" in k: return "ATK%" if "%" in k else "ATK"
    return "INNE"

def zoptymalizuj_ekwipunek_druzyny(lista_imion, boss_name):
    progi = PROGI_BOSSOW.get(boss_name, {"ACC": 230, "SPD": 190})
    pula_dostepnych_itemow = wszystkie_artefakty.copy()
    raport_koncowy = {}

    for i, imie in enumerate(lista_imion):
        if imie == "--- Wybierz ---": continue

        zdobyte_staty = {
            "HP": 16000, "ATK": 1200, "DEF": 1100, 
            "SPD": 100, "C.RATE": 15, "C.DMG": 60, "ACC": 0, "RES": 30
        }
        ekwipunek_bohatera = []
        wykorzystane_typy = set()
        
        # 1. OCENIAMY WSZYSTKIE 3526 ARTEFAKTÓW JEDNOCZEŚNIE
        lista_oceniona = []
        
        brakuje_acc = max(0, progi.get("ACC", 230) - zdobyte_staty["ACC"])
        brakuje_spd = max(0, progi.get("SPD", 190) - zdobyte_staty["SPD"])
        waga_spd = 1000 if brakuje_spd > 0 else 50
        waga_acc = 1000 if brakuje_acc > 0 else 50

        for art in pula_dostepnych_itemow:
            moc = 0
            main_clean = tlumacz_statystyke(art.get('main_stat', ''))
            try: val = float(art.get('value', 0))
            except: val = 0.0

            if val < 10 and ("%" in main_clean or main_clean in ["C.RATE", "C.DMG"]): val *= 100
            
            if main_clean == "SPD": moc += val * waga_spd
            elif main_clean == "ACC": moc += val * waga_acc
            elif "%" in main_clean or main_clean in ["C.RATE", "C.DMG"]: moc += val * 50
            
            for sub_k, sub_v in art.get('sub_stats', {}).items():
                sub_clean = tlumacz_statystyke(sub_k)
                try: s_val = float(sub_v)
                except: s_val = 0.0
                if s_val < 10 and ("%" in sub_clean or sub_clean in ["C.RATE", "C.DMG"]): s_val *= 100
                    
                if sub_clean == "SPD": moc += s_val * waga_spd
                elif sub_clean == "ACC": moc += s_val * waga_acc
                elif "%" in sub_clean or sub_clean in ["C.RATE", "C.DMG"]: moc += s_val * 50
            
            lista_oceniona.append({"art": art, "moc": moc})

        # 2. SORTUJEMY OD NAJLEPSZEGO
        lista_oceniona.sort(key=lambda x: x["moc"], reverse=True)

        # 3. ZABIERAMY 9 NAJLEPSZYCH DLA BOHATERA
        zalozone_sztuki = 0
        for item_data in lista_oceniona:
            if zalozone_sztuki >= 9:
                break # Bohater jest pełny
                
            art = item_data["art"]
            typ = str(art.get('kind', 'Nieznany'))
            
            # Zapobiegamy założeniu dwóch takich samych przedmiotów (jeśli znamy ich typ)
            if typ != "Nieznany" and typ != "Inny Typ" and typ in wykorzystane_typy:
                continue 
                
            ekwipunek_bohatera.append(art)
            try: pula_dostepnych_itemow.remove(art)
            except: pass
            
            wykorzystane_typy.add(typ)
            zalozone_sztuki += 1
            
            # Dodajemy statystyki do bohatera
            main_clean = tlumacz_statystyke(art.get('main_stat', ''))
            try: v_main = float(art.get('value', 0))
            except: v_main = 0.0
            if v_main < 10 and ("%" in main_clean or main_clean in ["C.RATE", "C.DMG"]): v_main *= 100
            
            zdobyte_staty[main_clean] = zdobyte_staty.get(main_clean, 0) + v_main
            
            for sub_k, sub_v in art.get('sub_stats', {}).items():
                sub_clean = tlumacz_statystyke(sub_k)
                try: s_val = float(sub_v)
                except: s_val = 0.0
                if s_val < 10 and ("%" in sub_clean or sub_clean in ["C.RATE", "C.DMG"]): s_val *= 100
                zdobyte_staty[sub_clean] = zdobyte_staty.get(sub_clean, 0) + s_val

        raport_koncowy[imie] = {"staty": zdobyte_staty, "cel": "CB"}
        
    return raport_koncowy

def uruchom_kalkulacje():
    wybrany_bohater = combo_bohater_opt.get()
    cel = combo_cel.get()
    
    for w in ramka_wynikow.winfo_children(): w.destroy()
        
    if wybrany_bohater == "--- Wybierz Bohatera ---":
        ctk.CTkLabel(ramka_wynikow, text="⚠️ Najpierw wybierz bohatera!").pack(pady=20)
        return

    stat_szukana = "SPD" if "Szybkość" in cel else ("HP" if "HP" in cel else "ATK")
    
    ctk.CTkLabel(ramka_wynikow, text=f"🔥 Optymalizacja dla: {wybrany_bohater}", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)

    dostepne_typy = ["Weapon", "Helmet", "Shield", "Gloves", "Chest", "Boots"]
    wybrane_itemy = []
    suma_z_itemow = 0
    
    # 1. SZUKAMY NAJLEPSZYCH SZTUK
    for typ in dostepne_typy:
        najlepszy_item = None
        max_wartosc = -1
        
        for art in wszystkie_artefakty:
            if art['kind'] != typ: continue
            
            # Liczymy moc: Main Stat + Substaty
            punkty = 0
            if art['main_stat'] == stat_szukana or (art['main_stat'] == stat_szukana + "%"):
                punkty += art['value']
            if stat_szukana in art['sub_stats']:
                punkty += art['sub_stats'][stat_szukana]
            if (stat_szukana + "%") in art['sub_stats']:
                punkty += art['sub_stats'][stat_szukana + "%"]
                
            if punkty > max_wartosc:
                max_wartosc = punkty
                najlepszy_item = art
        
        if najlepszy_item:
            wybrane_itemy.append(najlepszy_item)
            suma_z_itemow += max_wartosc
            
            # Wyświetlamy dany przedmiot
            kto_ma = najlepszy_item.get('equipped_on') or "Magazyn"
            kolor = "white" if kto_ma == "Magazyn" else "#ffcc00"
            txt = f"[{typ}] {najlepszy_item['set']} (+{round(max_wartosc, 1)} {stat_szukana}) -> {kto_ma}"
            ctk.CTkLabel(ramka_wynikow, text=txt, text_color=kolor).pack(anchor="w", padx=20)

    # 2. LICZYMY BONUSY ZA KOMPLETY (SETY)
    bonusy = oblicz_bonusy_zestawow(wybrane_itemy)
    bonus_z_setow = bonusy.get(stat_szukana, 0)
    
    # 3. PODSUMOWANIE
    suma_total = suma_z_itemow + bonus_z_setow
    
    ctk.CTkFrame(ramka_wynikow, height=2, fg_color="gray").pack(fill="x", pady=10, padx=20)
    
    if bonus_z_setow > 0:
        ctk.CTkLabel(ramka_wynikow, text=f"Bonus za skompletowane zestawy: +{round(bonus_z_setow, 1)} {stat_szukana}", text_color="#3BB9FF").pack()

    ctk.CTkLabel(ramka_wynikow, text=f"ŁĄCZNY ZYSK STATYSTYKI: +{round(suma_total, 1)}", 
                 font=ctk.CTkFont(size=18, weight="bold"), text_color="#00FF7F").pack(pady=10)


btn_start_opt = ctk.CTkButton(tab_optymalizator, text="🚀 Uruchom Kalkulacje", height=40, fg_color="#C21807", hover_color="#8A1105", command=uruchom_kalkulacje)
btn_start_opt.pack(pady=10)


# Ostatni szlif - upewniamy się, że combo_frakcja z poprzedniej funkcji "filtruj" istnieje (jako ukryte, by nie psuć kodu)
combo_frakcja = ctk.CTkComboBox(sidebar, values=["Wszystkie"]) # Zostawiamy w pamięci dla kompatybilności funkcji filtruj_bohaterow

app.mainloop()