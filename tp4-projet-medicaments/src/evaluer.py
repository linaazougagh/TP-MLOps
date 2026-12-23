
import pandas as pd
import json
import joblib
import matplotlib.pyplot as plt

from pathlib import Path
from sklearn.metrics import (
    f1_score,
    precision_score,
    recall_score,
    confusion_matrix,
    ConfusionMatrixDisplay
)

from variables import preparer_variables


# 1. Charger le modèle entraîné
contenu = joblib.load("models/modele.joblib")

modele = contenu["modele"]
effectifs_dci = contenu["effectifs_dci"]


# 2. Charger les données de test
test = pd.read_csv("data/prepare/test.csv")

print("\n===== EVALUATION =====")
print("Nombre de lignes de test :", len(test))


# 3. Préparer les variables numériques
# On réutilise les effectifs calculés pendant l'entraînement
X_test, y_test = preparer_variables(test, effectifs_dci)


# 4. Faire les prédictions
predictions = modele.predict(X_test)


# 5. Calculer les métriques
f1 = f1_score(y_test, predictions, pos_label=1)
precision = precision_score(
    y_test, predictions, pos_label=1, zero_division=0
)
rappel = recall_score(
    y_test, predictions, pos_label=1, zero_division=0
)


# 6. Afficher les résultats
print("F1-score :", round(f1, 4))
print("Précision :", round(precision, 4))
print("Rappel :", round(rappel, 4))


# 7. Créer le dossier des rapports
dossier = Path("reports")
dossier.mkdir(parents=True, exist_ok=True)


# 8. Enregistrer les métriques dans un fichier JSON
metriques = {
    "f1": round(float(f1), 4),
    "precision": round(float(precision), 4),
    "rappel": round(float(rappel), 4)
}

with open(dossier / "metrics.json", "w", encoding="utf-8") as f:
    json.dump(metriques, f, indent=4)

print("Métriques enregistrées : reports/metrics.json")


# 9. Calculer et afficher la matrice de confusion
matrice = confusion_matrix(y_test, predictions, labels=[0, 1])

affichage = ConfusionMatrixDisplay(
    confusion_matrix=matrice,
    display_labels=["Princeps", "Générique"]
)

affichage.plot(cmap="Blues", values_format="d")
plt.title("Matrice de confusion - Médicaments")
plt.tight_layout()


# 10. Enregistrer la matrice comme image
plt.savefig(dossier / "matrice_confusion.png", dpi=150)
plt.close()

print("Matrice enregistrée : reports/matrice_confusion.png")
print("\nÉvaluation terminée !")
