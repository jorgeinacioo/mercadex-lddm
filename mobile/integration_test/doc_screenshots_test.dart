// Walks through the app and marks the moments used as screenshots in the
// TI4 documentation (docs/ti4). Skipped unless DOC_SHOTS=true.
//
// Needs the API with a fresh seed and the app freshly installed. See
// docs/ti4/README.md for the capture script that listens to the
// `MX_SHOT:` markers and saves each screen.
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';
import 'package:mercadex/core/routing/app_router.dart';
import 'package:mercadex/main.dart' as app;

const _enabled = bool.fromEnvironment('DOC_SHOTS');
const _ackDir = String.fromEnvironment(
  'DOC_SHOTS_DIR',
  defaultValue: '/tmp/mx-shots/light',
);

void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('documentation screenshots', skip: !_enabled, (tester) async {
    Future<void> settle() => _settle(tester);
    Future<void> hideKeyboard() async {
      FocusManager.instance.primaryFocus?.unfocus();
      await settle();
    }

    Future<void> shot(String name) async {
      await hideKeyboard();
      // ignore: avoid_print
      print('MX_SHOT:$name');
      // The capture script creates this file once the screenshot is saved.
      // The simulator shares the Mac file system.
      final ack = File('$_ackDir/$name.done');
      for (var i = 0; i < 100 && !ack.existsSync(); i++) {
        await Future<void>.delayed(const Duration(milliseconds: 200));
      }
    }

    Future<void> scrollTo(Finder finder, {double delta = 250}) async {
      await tester.scrollUntilVisible(
        finder,
        delta,
        scrollable: find.byType(Scrollable).first,
      );
      await settle();
    }

    Future<void> addToList(String productId, {int quantity = 1}) async {
      appRouter.push('/product/$productId');
      await settle();
      await tester.tap(find.text('Adicionar à lista de compras'));
      await settle();
      for (var i = 1; i < quantity; i++) {
        await tester.tap(find.byTooltip('Aumentar'));
        await settle();
      }
    }

    await app.main();
    await shot('01-inicio');

    // Search without accents.
    await tester.enterText(find.byType(TextFormField).first, 'feijao');
    await tester.testTextInput.receiveAction(TextInputAction.search);
    await shot('02-busca');

    await addToList('arroz-5kg', quantity: 2);
    await shot('03-produto');
    await scrollTo(find.text('Viu outro preço?'));
    await shot('04-produto-precos');

    await addToList('feijao-1kg');
    await addToList('cafe-500g');
    await addToList('leite-1l');
    await addToList('pao-frances-1kg');

    appRouter.go('/shopping-list');
    await shot('05-lista');
    await tester.tap(find.text('Nome A–Z'));
    await shot('06-lista-ordenada');

    appRouter.push('/compare');
    await shot('07-comparacao');
    await tester.tap(find.text('Ver itens da cesta'));
    await shot('08-comparacao-itens');
    await scrollTo(find.text('Fora da comparação'));
    await shot('09-fora-da-comparacao');

    appRouter.push('/market/assai');
    await shot('10-mercado');

    // Report a sale price for rice at Carrefour, the runner-up.
    appRouter.push('/product/arroz-5kg');
    await settle();
    await scrollTo(find.text('Informar preço'));
    await tester.tap(find.text('Informar preço'));
    await settle();
    await tester.enterText(find.byType(TextFormField).at(0), 'jorge');
    await tester.enterText(find.byType(TextFormField).at(1), 'mercadex');
    await shot('11-login');
    await tester.tap(find.widgetWithText(FilledButton, 'Entrar'));
    await settle();
    await tester.tap(find.text('Carrefour'));
    await settle();
    await scrollTo(find.byType(TextFormField));
    await tester.enterText(find.byType(TextFormField), '23,90');
    await tester.testTextInput.receiveAction(TextInputAction.done);
    await scrollTo(find.text('Publicar preço'));
    await shot('12-informar-preco');
    await tester.tap(find.text('Publicar preço'));
    await settle();
    await shot('13-preco-publicado');
    await scrollTo(find.text('Por jorge · agora'));
    await shot('14-preco-autor');

    appRouter.push('/compare');
    await shot('15-comparacao-depois');

    // Scanner: the simulator has no camera, so the code is typed.
    appRouter.push('/scan');
    await shot('16-scanner');
    await tester.tap(find.text('Digitar o código'));
    await settle();
    await tester.enterText(find.byType(TextField).last, '7890000000000');
    await tester.tap(find.text('Buscar'));
    await shot('18-codigo-nao-encontrado');
    await tester.tap(find.text('Escanear novamente'));
    await settle();
    await tester.tap(find.text('Digitar o código'));
    await settle();
    await tester.enterText(find.byType(TextField).last, '2000000000077');
    await tester.tap(find.text('Buscar'));
    await shot('19-codigo-encontrado');

    appRouter.go('/profile');
    await shot('20-perfil');
    await tester.tap(find.text('Modo escuro'));
    await settle();
    appRouter.go('/');
    await shot('21-inicio-escuro');
    appRouter.push('/compare');
    await shot('22-comparacao-escura');
    appRouter.go('/profile');
    await settle();
    await tester.tap(find.text('Modo escuro'));
    await settle();
    appRouter.go('/');
    await shot('fim');
  });
}

/// Waits for animations and network requests to finish.
Future<void> _settle(WidgetTester tester) async {
  for (var i = 0; i < 12; i++) {
    await tester.pump(const Duration(milliseconds: 250));
  }
  await tester.pumpAndSettle(
    const Duration(milliseconds: 100),
    EnginePhase.sendSemanticsUpdate,
    const Duration(seconds: 20),
  );
}
