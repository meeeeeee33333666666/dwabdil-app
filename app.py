from typing import Any
import streamlit as st

st.set_page_config(page_title="DwaBdil", page_icon="💊", layout="centered")

MEDICAMENTS: list[dict[str, Any]] = []
    # --- 1. PARACETAMOL (22 entries) ---
    {"nom": "Doliprane 100mg (Sachet, boîte de 12)", "marque": "Doliprane", "portion": "100mg / sachet", "molecule": "paracetamol", "prix": 8.60},
    {"nom": "Doliprane 100mg (Suppositoire, boîte de 10)", "marque": "Doliprane", "portion": "100mg / suppo", "molecule": "paracetamol", "prix": 8.60},
    {"nom": "Doliprane 150mg (Sachet, boîte de 12)", "marque": "Doliprane", "portion": "150mg / sachet", "molecule": "paracetamol", "prix": 9.70},
    {"nom": "Doliprane 150mg (Suppositoire, boîte de 10)", "marque": "Doliprane", "portion": "150mg / suppo", "molecule": "paracetamol", "prix": 9.70},
    {"nom": "Doliprane 200mg (Sachet, boîte de 12)", "marque": "Doliprane", "portion": "200mg / sachet", "molecule": "paracetamol", "prix": 11.20},
    {"nom": "Doliprane 200mg (Suppositoire, boîte de 10)", "marque": "Doliprane", "portion": "200mg / suppo", "molecule": "paracetamol", "prix": 11.70},
    {"nom": "Doliprane 300mg (Sachet, boîte de 12)", "marque": "Doliprane", "portion": "300mg / sachet", "molecule": "paracetamol", "prix": 12.80},
    {"nom": "Doliprane 300mg (Suppositoire, boîte de 10)", "marque": "Doliprane", "portion": "300mg / suppo", "molecule": "paracetamol", "prix": 12.80},
    {"nom": "Doliprane 500mg (Comprimé sécable, boîte de 20)", "marque": "Doliprane", "portion": "500mg / cp", "molecule": "paracetamol", "prix": 10.30},
    {"nom": "Doliprane 500mg (Sachet, boîte de 12)", "marque": "Doliprane", "portion": "500mg / sachet", "molecule": "paracetamol", "prix": 14.40},
    {"nom": "Doliprane 500mg (Gélule, boîte de 16)", "marque": "Doliprane", "portion": "500mg / gélule", "molecule": "paracetamol", "prix": 15.30},
    {"nom": "Doliprane 500mg (Comprimé effervescent, boîte de 16)", "marque": "Doliprane", "portion": "500mg / eff", "molecule": "paracetamol", "prix": 15.80},
    {"nom": "Doliprane 500mg (Comprimé orodispersible, boîte de 12)", "marque": "Doliprane", "portion": "500mg / oro", "molecule": "paracetamol", "prix": 16.00},
    {"nom": "Doliprane 1000mg (Comprimé sécable, boîte de 10)", "marque": "Doliprane", "portion": "1000mg / cp", "molecule": "paracetamol", "prix": 14.00},
    {"nom": "Doliprane 1000mg (Suppositoire, boîte de 10)", "marque": "Doliprane", "portion": "1000mg / suppo", "molecule": "paracetamol", "prix": 14.40},
    {"nom": "Doliprane 1000mg (Comprimé effervescent, boîte de 10)", "marque": "Doliprane", "portion": "1000mg / eff", "molecule": "paracetamol", "prix": 14.60},
    {"nom": "Dolostop 100mg (Sachet, boîte de 10)", "marque": "Dolostop", "portion": "100mg / sachet", "molecule": "paracetamol", "prix": 8.00},
    {"nom": "Dolostop 500mg (Comprimé, boîte de 20)", "marque": "Dolostop", "portion": "500mg / cp", "molecule": "paracetamol", "prix": 10.20},
    {"nom": "Dolostop 500mg (Comprimé effervescent, boîte de 16)", "marque": "Dolostop", "portion": "500mg / eff", "molecule": "paracetamol", "prix": 13.50},
    {"nom": "Dolostop 1000mg (Comprimé, boîte de 8)", "marque": "Dolostop", "portion": "1000mg / cp", "molecule": "paracetamol", "prix": 10.60},
    {"nom": "Andol 500mg (Comprimé effervescent, boîte de 16)", "marque": "Andol", "portion": "500mg / eff", "molecule": "paracetamol", "prix": 14.00},
    {"nom": "Efferalgan 500mg (Comprimé effervescent, boîte de 16)", "marque": "Efferalgan", "portion": "500mg / eff", "molecule": "paracetamol", "prix": 14.90},

    # --- 2. IBUPROFENE (16 entries) ---
    {"nom": "Algantil 200mg (Comprimé effervescent, boîte de 10)", "marque": "Algantil", "portion": "200mg / eff", "molecule": "ibuprofene", "prix": 13.90},
    {"nom": "Algantil 200mg (Comprimé enrobé)", "marque": "Algantil", "portion": "200mg / cp", "molecule": "ibuprofene", "prix": 18.40},
    {"nom": "Algantil 250mg (Suppositoire)", "marque": "Algantil", "portion": "250mg / suppo", "molecule": "ibuprofene", "prix": 15.60},
    {"nom": "Algantil 2% (Suspension buvable)", "marque": "Algantil", "portion": "2% susp", "molecule": "ibuprofene", "prix": 20.60},
    {"nom": "Algantil 5% (Gel dermique)", "marque": "Algantil", "portion": "5% gel", "molecule": "ibuprofene", "prix": 24.60},
    {"nom": "Nurodol 200mg (Comprimé enrobé)", "marque": "Nurodol", "portion": "200mg / cp", "molecule": "ibuprofene", "prix": 15.90},
    {"nom": "Nurodol Enfant 20mg/ml (Suspension buvable)", "marque": "Nurodol", "portion": "20mg/ml", "molecule": "ibuprofene", "prix": 17.70},
    {"nom": "Nurodol 400mg (Comprimé enrobé)", "marque": "Nurodol", "portion": "400mg / cp", "molecule": "ibuprofene", "prix": 28.00},
    {"nom": "Dolifen 20mg/ml (Suspension buvable)", "marque": "Dolifen", "portion": "20mg/ml", "molecule": "ibuprofene", "prix": 19.10},
    {"nom": "Dolifen 400mg (Comprimé pelliculé)", "marque": "Dolifen", "portion": "400mg / cp", "molecule": "ibuprofene", "prix": 27.10},
    {"nom": "Dolifen 600mg (Comprimé pelliculé)", "marque": "Dolifen", "portion": "600mg / cp", "molecule": "ibuprofene", "prix": 27.20},
    {"nom": "Brufen 100mg (Suspension pédiatrique)", "marque": "Brufen", "portion": "100mg susp", "molecule": "ibuprofene", "prix": 21.00},
    {"nom": "Brufen 400mg (Comprimé enrobé)", "marque": "Brufen", "portion": "400mg / cp", "molecule": "ibuprofene", "prix": 33.00},
    {"nom": "Intralgis 100mg/5ml (Suspension buvable)", "marque": "Intralgis", "portion": "100mg/5ml", "molecule": "ibuprofene", "prix": 20.60},
    {"nom": "Intralgis 200mg (Comprimé)", "marque": "Intralgis", "portion": "200mg / cp", "molecule": "ibuprofene", "prix": 21.20},
    {"nom": "No-Dol Fen 400mg (Comprimé pelliculé)", "marque": "No-Dol Fen", "portion": "400mg / cp", "molecule": "ibuprofene", "prix": 27.50},

    # --- 3. DICLOFENAC (16 entries) ---
    {"nom": "Voltarene 12.5mg (Suppositoire)", "marque": "Voltarene", "portion": "12.5mg / suppo", "molecule": "diclofenac", "prix": 11.70},
    {"nom": "Voltarene 25mg (Suppositoire)", "marque": "Voltarene", "portion": "25mg / suppo", "molecule": "diclofenac", "prix": 15.30},
    {"nom": "Voltarene 75mg/3ml (Ampoule injectable, petit format)", "marque": "Voltarene", "portion": "75mg/3ml inj", "molecule": "diclofenac", "prix": 21.80},
    {"nom": "Voltarene 75mg/3ml (Ampoule injectable, grand format)", "marque": "Voltarene", "portion": "75mg/3ml inj", "molecule": "diclofenac", "prix": 52.60},
    {"nom": "Voltarene 100mg (Suppositoire)", "marque": "Voltarene", "portion": "100mg / suppo", "molecule": "diclofenac", "prix": 25.20},
    {"nom": "Voltarene LP 100mg (Comprimé à libération prolongée)", "marque": "Voltarene", "portion": "100mg LP", "molecule": "diclofenac", "prix": 48.00},
    {"nom": "Voltarene SR 75mg (Comprimé LP)", "marque": "Voltarene", "portion": "75mg LP", "molecule": "diclofenac", "prix": 58.40},
    {"nom": "Voltarene Emulgel 1% (Gel émulsion)", "marque": "Voltarene", "portion": "1% gel", "molecule": "diclofenac", "prix": 41.90},
    {"nom": "Cataflam 25mg (Dragée)", "marque": "Cataflam", "portion": "25mg / dragée", "molecule": "diclofenac", "prix": 22.40},
    {"nom": "Cataflam 50mg (Dragée, boîte de 20)", "marque": "Cataflam", "portion": "50mg / dragée", "molecule": "diclofenac", "prix": 42.60},
    {"nom": "Difal 25mg (Suppositoire)", "marque": "Difal", "portion": "25mg / suppo", "molecule": "diclofenac", "prix": 11.10},
    {"nom": "Difal 100mg (Suppositoire)", "marque": "Difal", "portion": "100mg / suppo", "molecule": "diclofenac", "prix": 30.}
