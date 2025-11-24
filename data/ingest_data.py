import os
import pandas as pd
import urllib.request

# Configuration des chemins
RAW_DATA_PATH = os.path.join("data", "raw", "reddit.csv")
DATA_URL = "https://raw.githubusercontent.com/Himanshu-1703/reddit-sentiment-analysis/refs/heads/main/data/reddit.csv"

def download_data():
    """Télécharge le dataset si non présent."""
    if not os.path.exists(os.path.dirname(RAW_DATA_PATH)):
        os.makedirs(os.path.dirname(RAW_DATA_PATH))
    
    print(f"Téléchargement depuis {DATA_URL}...")
    try:
        urllib.request.urlretrieve(DATA_URL, RAW_DATA_PATH)
        print(f"Fichier sauvegardé dans : {RAW_DATA_PATH}")
    except Exception as e:
        print(f"Erreur lors du téléchargement : {e}")

def analyze_data():
    """Affiche les statistiques du dataset."""
    if not os.path.exists(RAW_DATA_PATH):
        print("Fichier non trouvé.")
        return

    # Charger les données (le dataset Reddit utilise souvent 'clean_comment' et 'category')
    df = pd.read_csv(RAW_DATA_PATH)
    
    print("\n--- STATISTIQUES DU DATASET ---")
    print(f"Nombre total de commentaires : {len(df)}")
    print("\nAperçu des colonnes :")
    print(df.columns.tolist())
    
    print("\nDistribution des labels (category) :")
    # Note: Dans ce dataset spécifique, -1 = Négatif, 0 = Neutre, 1 = Positif
    print(df['category'].value_counts())
    
    print("\nExemple de données :")
    print(df.head())

if __name__ == "__main__":
    download_data()
    analyze_data()