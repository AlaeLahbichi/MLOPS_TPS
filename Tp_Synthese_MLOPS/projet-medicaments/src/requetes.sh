#!/usr/bin/env bash
# Requêtes curl équivalentes à appeler_service.py (ZADRYL = générique, VIVALAN = princeps).
URL=http://127.0.0.1:8000/invocations
COLS='["PPV","PH","PRIX_BR","TAUX_REMB","DOSAGE","DOSAGE_MANQUANT","LOG_PPV","RATIO_PH_PPV","NB_PRESENTATIONS_DCI","NB_NOMS_DCI","PRIX_RELATIF_DCI"]'

echo "--- requête valide"
curl -s -X POST $URL -H "Content-Type: application/json" -d "{\"dataframe_split\": {\"columns\": $COLS, \"data\": [
  [31.9, 19.9, 31.9, 0.7, 1.0, 0.0, 3.493472657771326, 0.6238244514106583, 31.0, 11.0, 0.8394736842105263],
  [60.7, 40.1, 60.7, 0.0, 100.0, 0.0, 4.122283930911342, 0.6606260296540363, 2.0, 2.0, 0.38344914718888186]]}}"
echo; echo "--- requête invalide"
curl -s -X POST $URL -H "Content-Type: application/json" \
  -d '{"dataframe_split": {"columns": ["PPV","PH","PRIX_BR"], "data": [[31.9, "dix-neuf", 31.9]]}}'
echo
