import 'package:flutter/material.dart';

import 'config.dart';
import 'scenarios.dart';
import 'service_fraude.dart';

void main() => runApp(const MaterialApp(
      debugShowCheckedModeBanner: false,
      home: EcranVerification(),
    ));

class EcranVerification extends StatefulWidget {
  const EcranVerification({super.key});
  @override
  State<EcranVerification> createState() => _EtatEcran();
}

class _EtatEcran extends State<EcranVerification> {
  final service = ServiceFraude(urlApi, cleApi); // adresse et cle : lib/config.dart
  final montant = TextEditingController();
  final anciennete = TextEditingController();
  final freq24h = TextEditingController();
  bool nuit = true;
  bool enCours = false; // etat 2 : chargement
  Prediction? resultat; // etat 3 : resultat
  String? erreur; // etat 4 : erreur

  @override
  void initState() {
    super.initState();
    actualiser();
  }

  /// Bouton Actualiser : un nouveau cas de test pre-rempli.
  void actualiser() {
    final cas = tirerCas();
    setState(() {
      montant.text = '${cas['montant']}';
      anciennete.text = '${cas['anciennete']}';
      freq24h.text = '${cas['freq_24h']}';
      nuit = cas['nuit'] == 1;
      resultat = null;
      erreur = null;
    });
  }

  Future<void> verifier() async {
    setState(() {
      enCours = true;
      resultat = null;
      erreur = null;
    });
    try {
      // saisie non numerique -> -1 -> refusee par l'API (422)
      final p = await service.predire({
        'montant': num.tryParse(montant.text) ?? -1,
        'anciennete': int.tryParse(anciennete.text) ?? -1,
        'freq_24h': int.tryParse(freq24h.text) ?? -1,
        'nuit': nuit ? 1 : 0,
      });
      setState(() => resultat = p);
    } on ErreurService catch (e) {
      setState(() => erreur = e.message);
    } finally {
      if (mounted) setState(() => enCours = false);
    }
  }

  Widget champ(String libelle, TextEditingController c) => TextField(
        controller: c,
        keyboardType: TextInputType.number,
        decoration: InputDecoration(labelText: libelle),
      );

  Widget carte(String texte, bool alerte) => Container(
        margin: const EdgeInsets.only(top: 20),
        padding: const EdgeInsets.all(14),
        color: alerte ? const Color(0xFFFDF1F0) : const Color(0xFFD6F1EA),
        child: Text(texte,
            style: TextStyle(
                fontWeight: FontWeight.bold,
                fontSize: 17,
                color: alerte ? const Color(0xFFB03E38) : const Color(0xFF0B4F47))),
      );

  /// Carte du resultat : verdict en gras, probabilite, puis modele et reference en petit.
  Widget carteResultat(Prediction p) => Container(
        margin: const EdgeInsets.only(top: 20),
        padding: const EdgeInsets.all(14),
        decoration: BoxDecoration(
          color: p.fraude ? const Color(0xFFFDF1F0) : const Color(0xFFD6F1EA),
          borderRadius: BorderRadius.circular(8),
        ),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text(p.fraude ? '🚨 Fraude probable' : '✅ Transaction normale',
              style: const TextStyle(
                  fontWeight: FontWeight.bold, fontSize: 17, color: Color(0xFF22304F))),
          const SizedBox(height: 4),
          Text('📊 Probabilite : ${p.probabilite}'),
          const SizedBox(height: 4),
          Text('🧠 modele ${p.versionModele} - 🔖 ref. ${p.idRequete}',
              style: const TextStyle(fontSize: 13, color: Color(0xFF6B7791))),
        ]),
      );

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('Controle de fraude')),
        body: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            champ('Montant (MAD)', montant),
            champ('Anciennete du compte (mois)', anciennete),
            champ('Operations sur 24 h', freq24h),
            SwitchListTile(
              title: const Text('Operation de nuit'),
              value: nuit,
              onChanged: (v) => setState(() => nuit = v),
            ),
            Row(children: [
              FilledButton(
                onPressed: enCours ? null : verifier, // bouton bloque pendant l'appel
                child: enCours
                    ? const SizedBox(
                        width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2))
                    : const Text('Verifier'),
              ),
              const SizedBox(width: 10),
              OutlinedButton(
                onPressed: enCours ? null : actualiser,
                child: const Text('Actualiser'),
              ),
            ]),
            if (resultat != null) carteResultat(resultat!),
            if (erreur != null) carte('⚠️ ${erreur!}', true),
          ],
        ),
      );
}
