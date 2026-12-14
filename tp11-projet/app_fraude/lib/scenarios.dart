// Cas de test tires au hasard pour pre-remplir le formulaire a chaque actualisation.
import 'dart:math';

final _hasard = Random();

const casFixes = [
  {'montant': 1800, 'anciennete': 30, 'freq_24h': 4, 'nuit': 1}, // Mme Benali (reference)
  {'montant': 250, 'anciennete': 84, 'freq_24h': 1, 'nuit': 0}, // transaction normale
  {'montant': 12000, 'anciennete': 2, 'freq_24h': 15, 'nuit': 1}, // fraude evidente
  {'montant': -5, 'anciennete': 30, 'freq_24h': 4, 'nuit': 1}, // montant negatif (422)
  {'montant': 900, 'anciennete': 700, 'freq_24h': 2, 'nuit': 0}, // anciennete hors bornes (422)
];

/// Un cas fixe ou des valeurs aleatoires, une fois sur deux.
Map<String, num> tirerCas() {
  if (_hasard.nextBool()) return casFixes[_hasard.nextInt(casFixes.length)];
  return {
    'montant': ((10 + _hasard.nextDouble() * 19990) * 100).round() / 100,
    'anciennete': _hasard.nextInt(241),
    'freq_24h': _hasard.nextInt(26),
    'nuit': _hasard.nextInt(2),
  };
}
