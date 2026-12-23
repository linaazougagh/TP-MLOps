# 1. Image de base : Python 3.12
FROM python:3.12-slim

# 2. Dossier de travail
WORKDIR /app

# 3. Installer les dependances
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copier le code et le modele
COPY api/ ./api/
COPY models/ ./models/

# 5. Exposer le port et demarrer l'API
EXPOSE 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
