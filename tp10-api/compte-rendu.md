# TP10 — Compte rendu (reponses aux 9 questions)

1. **Flask 500 vs FastAPI 422 :** FastAPI aide le client : il identifie `montant` comme invalide dans une reponse JSON structuree. Le 500 Flask suggere une erreur serveur et ne precise pas la faute du client.
2. **404 / 405 / 422 :** 404 route inexistante ; 405 route existante mais methode HTTP interdite ; 422 corps JSON present mais non conforme au schema.
3. **Mediane API chargee une fois :** [a mesurer] ms ; **rechargement :** [a mesurer] ms ; **rapport :** [a calculer]. Les tests fonctionnels verifient le resultat et non la latence ; un test de performance aurait detecte le probleme.
4. **Debit avec 1 worker :** [a mesurer] req/s ; **avec 2 workers :** [a mesurer] req/s. Non, la limite de 60/min n'est pas globale avec 2 workers : chaque processus a son propre dictionnaire en memoire ; il faut un compteur partage (Redis, passerelle API).
5. **Cle longue en HTTP :** non, elle aurait aussi ete lisible. Combiner toujours authentification et HTTPS.
6. **Brute force avant le limiteur :** limiter les tentatives d'authentification par IP ou identifiant au niveau du reverse proxy, ajouter delais et alertes, et filtrer a la passerelle/WAF.
7. **.env ignore :** `.gitignore` evite sa publication dans Git ; `.dockerignore` evite son inclusion dans le contexte et l'image Docker. En production, utiliser un gestionnaire de secrets ou une injection securisee a l'execution.
8. **Prediction pour nuit=7 :** plus dangereux qu'un 500 car le service renvoie une decision apparemment valide pour des donnees incoherentes, ce qui peut provoquer une mauvaise decision metier sans alerte.
9. **Code vs deploiement :** validation, verification de cle, gestion discrete des erreurs, limitation de debit simple et journalisation sont dans le code ; HTTPS, gestion des secrets a l'execution, permissions du conteneur, exposition reseau et limitation globale necessitent aussi l'infrastructure.

## Captures a ajouter

- [ ] Flask 500 et FastAPI 422 pour montant=abc
- [ ] Espion HTTP et HTTPS
- [ ] Dictionnaire sur les deux versions
- [ ] Docker `whoami` et `touch` sur les deux conteneurs
