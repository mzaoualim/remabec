# Groupe Rémabec — H&S / Incidents & CAPA (MVP Streamlit)

MVP "24h avant entrevue" pour démontrer une solution **conformité + data** :
- registre incidents / quasi-accidents
- contrôles de qualité
- scoring explicable (risque)
- suivi CAPA + échéances
- exports audit-ready (CSV + JSON + PDF + ZIP)

## Lancer
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

> Par défaut, l'app utilise des **données synthétiques**.
