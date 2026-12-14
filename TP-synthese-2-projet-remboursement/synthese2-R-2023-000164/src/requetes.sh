#!/bin/bash
# C6 en ligne de commande : requete valide puis requete sans 'dosage' (medicament personnel STRATTERA 18 MG)
URL="http://[::1]:${1:-8000}/invocations"
echo "--- requete valide"
curl -s -g -w "\ncode HTTP %{http_code}\n" -H "Content-Type: application/json" -X POST "$URL" -d '{"dataframe_split": {"columns": ["ppv","ph","prix_br","ecart_br","dosage","generique","nb_meme_dci","injectable","comprime"], "data": [[1066.3, 705.4, 1066.3, 0.0, 18.0, 0, 10, 0, 0]]}}'
echo "--- requete sans dosage"
curl -s -g -w "\ncode HTTP %{http_code}\n" -H "Content-Type: application/json" -X POST "$URL" -d '{"dataframe_split": {"columns": ["ppv","ph","prix_br","ecart_br","generique","nb_meme_dci","injectable","comprime"], "data": [[1066.3, 705.4, 1066.3, 0.0, 0, 10, 0, 0]]}}'
