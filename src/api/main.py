from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import joblib
import os
import numpy as np
from typing import List, Dict

# --- 1. CONFIGURATION DE L'APPLICATION ---
app = FastAPI(
    title="YouTube Sentiment API",
    description="API MLOps pour l'analyse de sentiment YouTube",
    version="1.0.0"
)

# Configuration CORS (Vital pour l'extension Chrome)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 2. GESTION DU MODÈLE ---
MODEL_PATH = os.path.join("models", "sentiment_model.joblib")
model = None

@app.on_event("startup")
def load_model():
    """Charge le modèle ML au démarrage du serveur."""
    global model
    try:
        if os.path.exists(MODEL_PATH):
            model = joblib.load(MODEL_PATH)
            print(f"✅ Modèle chargé avec succès : {MODEL_PATH}")
        else:
            print(f"❌ ALERTE : Modèle introuvable à {MODEL_PATH}")
    except Exception as e:
        print(f"❌ Erreur critique au chargement : {e}")

# --- 3. SCHÉMAS DE DONNÉES (Pydantic) ---
class CommentInput(BaseModel):
    comments: List[str]

class SentimentStat(BaseModel):
    total: int
    positive_count: int
    neutral_count: int
    negative_count: int
    positive_ratio: float

class PredictionResponse(BaseModel):
    results: List[Dict]
    stats: SentimentStat

# --- 4. ENDPOINTS ---

@app.get("/health")
def health_check():
    """Vérifie l'état de l'API et si le modèle est prêt."""
    if model is None:
        raise HTTPException(status_code=503, detail="Modèle non chargé")
    return {"status": "healthy", "model_loaded": True}

@app.post("/predict_batch", response_model=PredictionResponse)
def predict_batch(input_data: CommentInput):
    """
    Analyse un batch de commentaires.
    Retourne les prédictions individuelles ET les statistiques globales.
    """
    if not model:
        raise HTTPException(status_code=503, detail="Service indisponible (Modèle manquant)")
    
    if not input_data.comments:
        return {
            "results": [],
            "stats": {"total": 0, "positive_count": 0, "neutral_count": 0, "negative_count": 0, "positive_ratio": 0.0}
        }

    try:
        # 1. Prédiction
        predictions = model.predict(input_data.comments)
        probas = model.predict_proba(input_data.comments).max(axis=1)
        
        # 2. Construction des résultats individuels
        results = []
        label_map = {-1: "Négatif", 0: "Neutre", 1: "Positif"}
        
        for text, pred, prob in zip(input_data.comments, predictions, probas):
            results.append({
                "comment": text,  # <--- C'EST CETTE LIGNE QUI EST VITALE !
                "sentiment": int(pred),
                "label": label_map.get(int(pred)),
                "confidence": round(float(prob), 4)
            })

        # 3. Calcul des statistiques
        pred_array = np.array(predictions)
        pos_count = int(np.sum(pred_array == 1))
        neu_count = int(np.sum(pred_array == 0))
        neg_count = int(np.sum(pred_array == -1))
        total = len(input_data.comments)
        
        stats = {
            "total": total,
            "positive_count": pos_count,
            "neutral_count": neu_count,
            "negative_count": neg_count,
            "positive_ratio": round(pos_count / total, 2) if total > 0 else 0
        }

        return {"results": results, "stats": stats}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur de traitement : {str(e)}")