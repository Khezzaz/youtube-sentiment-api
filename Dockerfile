# 1. Image de base Python légère
FROM python:3.10-slim

# 2. On se place dans le dossier /code du conteneur
WORKDIR /code

# 3. Copie des requirements pour le cache
COPY ./requirements.txt /code/requirements.txt

# 4. Installation des librairies
RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

# 5. Copie de tout votre projet dans le conteneur
COPY . /code

# 6. Création d'un utilisateur sécurisé (Requis par Hugging Face)
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH

WORKDIR $HOME/app

COPY --chown=user . $HOME/app

# 7. Ouverture du port 7860
EXPOSE 7860

# 8. Lancement de app.py
CMD ["python", "app.py"]