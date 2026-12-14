import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:app_fraude/main.dart';

void main() {
  testWidgets("L'ecran affiche le formulaire pre-rempli et les deux boutons", (tester) async {
    await tester.pumpWidget(const MaterialApp(home: EcranVerification()));
    expect(find.text('Controle de fraude'), findsOneWidget);
    expect(find.byType(TextField), findsNWidgets(3));
    expect(find.text('Verifier'), findsOneWidget);
    expect(find.text('Actualiser'), findsOneWidget);
  });
}
