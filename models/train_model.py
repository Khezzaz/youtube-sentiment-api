import pandas as pd
import time
import joblib
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import GridSearchCV
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix

# --- CONFIGURATION ---
PROCESSED_DATA_PATH = os.path.join("data", "processed")
MODEL_PATH = os.path.join("models", "sentiment_model.joblib")

def load_data():
    """Charge les données d'entraînement et de test."""
    print("Chargement des données...")
    train_df = pd.read_csv(os.path.join(PROCESSED_DATA_PATH, "train.csv"))
    test_df = pd.read_csv(os.path.join(PROCESSED_DATA_PATH, "test.csv"))
    
    # Suppression des NaN éventuels
    train_df = train_df.dropna(subset=['text', 'label'])
    test_df = test_df.dropna(subset=['text', 'label'])
    
    return train_df['text'], train_df['label'], test_df['text'], test_df['label']

def train_and_evaluate():
    X_train, y_train, X_test, y_test = load_data()

    # 1. Création du Pipeline
    # Le pipeline enchaîne : Vectorisation (Texte -> Chiffres) puis Modèle (Classification)
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(stop_words='english')),
        ('clf', LogisticRegression(solver='liblinear', multi_class='auto'))
    ])

    # 2. Définition de la grille d'hyperparamètres pour l'optimisation
    # Nous testons plusieurs combinaisons pour trouver la meilleure
    parameters = {
        'tfidf__max_features': [2000, 5000],        # Limiter le vocabulaire
        'tfidf__ngram_range': [(1, 1), (1, 2)],     # (1,2) permet de capturer "not good"
        'clf__C': [0.1, 1, 10],                     # Force de la régularisation
    }

    print("\nDébut de l'optimisation (GridSearch)... cela peut prendre un moment.")
    grid_search = GridSearchCV(pipeline, parameters, cv=3, n_jobs=-1, verbose=1)
    grid_search.fit(X_train, y_train)

    print(f"Meilleurs paramètres trouvés : {grid_search.best_params_}")
    
    # Le meilleur modèle est automatiquement sélectionné
    best_model = grid_search.best_estimator_

    # 3. Évaluation sur le jeu de test
    print("\n--- ÉVALUATION DU MODÈLE ---")
    predictions = best_model.predict(X_test)
    
    acc = accuracy_score(y_test, predictions)
    print(f"Accuracy : {acc:.4f}")
    print("\nRapport de classification :")
    print(classification_report(y_test, predictions))
    
    print("Matrice de confusion :")
    print(confusion_matrix(y_test, predictions))

    # 4. Test de performance (Temps d'inférence)
    # On simule un batch de 50 commentaires
    sample_batch = X_test.iloc[:50].tolist()
    if len(sample_batch) < 50:
        sample_batch = (sample_batch * 50)[:50] # Remplissage si pas assez de données
        
    start_time = time.time()
    best_model.predict(sample_batch)
    end_time = time.time()
    
    inference_time = (end_time - start_time) * 1000 # conversion en ms
    print(f"\nTemps d'inférence pour 50 commentaires : {inference_time:.2f} ms")
    
    if inference_time < 100:
        print("Critère de temps validé (< 100ms)")
    else:
        print("Attention : Temps d'inférence trop élevé")

    # 5. Sauvegarde du modèle
    if not os.path.exists("models"):
        os.makedirs("models")
        
    joblib.dump(best_model, MODEL_PATH)
    print(f"\nModèle sauvegardé avec succès dans : {MODEL_PATH}")

if __name__ == "__main__":
    train_and_evaluate()