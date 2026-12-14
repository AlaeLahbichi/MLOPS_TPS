// Cas de test tires au hasard pour pre-remplir le formulaire a chaque actualisation.
const CAS_FIXES = [
  { montant: 1800, anciennete: 30, freq_24h: 4, nuit: 1 },   // Mme Benali (reference)
  { montant: 250, anciennete: 84, freq_24h: 1, nuit: 0 },    // transaction normale
  { montant: 12000, anciennete: 2, freq_24h: 15, nuit: 1 },  // fraude evidente
  { montant: -5, anciennete: 30, freq_24h: 4, nuit: 1 },     // montant negatif (422)
  { montant: 900, anciennete: 700, freq_24h: 2, nuit: 0 },   // anciennete hors bornes (422)
];

const entier = (n) => Math.floor(Math.random() * n);

// Un cas fixe ou des valeurs aleatoires, une fois sur deux.
export function tirerCas() {
  if (Math.random() < 0.5) return CAS_FIXES[entier(CAS_FIXES.length)];
  return {
    montant: Math.round((10 + Math.random() * 19990) * 100) / 100,
    anciennete: entier(241),
    freq_24h: entier(26),
    nuit: entier(2),
  };
}
