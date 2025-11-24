import pandas as pd
import re
import os
from sklearn.model_selection import train_test_split

# Chemins
RAW_DATA_PATH = os.path.join("data", "raw", "reddit.csv")
PROCESSED_DATA_PATH = os.path.join("data", "processed")

def clean_text(text):
    """Nettoie le texte brut."""
    if not isinstance(text, str):
        return ""
    
    # Convertir en minuscule
    text = text.lower()
    # Supprimer les URLs
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
    # Supprimer les mentions (@user)
    text = re.sub(r'@\w+', '', text)
    # Supprimer les caractères spéciaux et chiffres (garder lettres et espaces)
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    # Supprimer les espaces multiples
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text

def process_data():
    """Charge, nettoie et sauvegarde les données splittées."""
    if not os.path.exists(RAW_DATA_PATH):
        print("Erreur : Données brutes introuvables.")
        return

    df = pd.read_csv(RAW_DATA_PATH)
    
    # 1. Renommer les colonnes pour standardiser (selon énoncé: text, label)
    # Le dataset Reddit a souvent 'clean_comment' comme texte et 'category' comme label
    if 'clean_comment' in df.columns:
        df = df.rename(columns={'clean_comment': 'text', 'category': 'label'})
    
    # 2. Nettoyage
    print("Nettoyage des textes en cours...")
    df['text'] = df['text'].apply(clean_text)
    
    # Supprimer les lignes vides après nettoyage
    df = df[df['text'] != ""]
    df = df.dropna()

    # 3. Gestion du déséquilibre (Optionnel mais recommandé)
    # On affiche juste la distribution pour vérifier
    print("\nDistribution après nettoyage :")
    print(df['label'].value_counts())

    # 4. Split Train/Test (80% train, 20% test)
    # stratify=df['label'] assure la même proportion de classes dans train et test
    train_df, test_df = train_test_split(
        df[['text', 'label']], 
        test_size=0.2, 
        random_state=42, 
        stratify=df['label']
    )

    # 5. Sauvegarde
    if not os.path.exists(PROCESSED_DATA_PATH):
        os.makedirs(PROCESSED_DATA_PATH)
        
    train_df.to_csv(os.path.join(PROCESSED_DATA_PATH, "train.csv"), index=False)
    test_df.to_csv(os.path.join(PROCESSED_DATA_PATH, "test.csv"), index=False)
    
    print(f"\nDonnées traitées sauvegardées dans {PROCESSED_DATA_PATH}")
    print(f"Taille Train : {len(train_df)}")
    print(f"Taille Test : {len(test_df)}")

if __name__ == "__main__":
    process_data()