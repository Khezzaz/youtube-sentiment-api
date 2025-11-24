import uvicorn
# On importe l'objet 'app' depuis votre fichier src/api/main.py
from src.api.main import app

if __name__ == "__main__":
    # Hugging Face impose le port 7860
    uvicorn.run(app, host="0.0.0.0", port=7860)