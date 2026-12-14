# Jeu synthetique de substitution pour data/transactions.csv (TP 3 indisponible)
# 5000 lignes, colonnes montant, anciennete, freq_24h, nuit, fraude ; 568 fraudes
import numpy as np, pandas as pd
rng = np.random.default_rng(42)
n, n_fraude = 5000, 568
fraude = np.zeros(n, dtype=int); fraude[rng.choice(n, n_fraude, replace=False)] = 1
f = fraude == 1
montant = np.where(f, rng.lognormal(6.3, 0.8, n), rng.lognormal(5.2, 0.9, n)).round(2)
anciennete = np.where(f, rng.gamma(1.5, 10, n), rng.gamma(3, 25, n)).round().astype(int)
freq_24h = np.where(f, rng.poisson(5, n), rng.poisson(2, n))
nuit = np.where(f, rng.random(n) < 0.55, rng.random(n) < 0.2).astype(int)
pd.DataFrame({'montant': montant, 'anciennete': anciennete, 'freq_24h': freq_24h,
              'nuit': nuit, 'fraude': fraude}).to_csv('data/transactions.csv', index=False)
print('ecrit data/transactions.csv :', n, 'lignes,', fraude.sum(), 'fraudes')
