import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mercadex/core/theme/app_theme.dart';
import 'package:mercadex/core/theme/theme_mode_provider.dart';
import 'package:mercadex/core/theme/theme_preferences.dart';
import 'package:mercadex/features/profile/presentation/pages/profile_page.dart';

class _MemoryThemePreferences implements ThemePreferences {
  @override
  Future<bool> readDarkMode() async => false;

  @override
  Future<void> writeDarkMode(bool value) async {}
}

void main() {
  testWidgets('about sheet fits a small screen without overflowing', (
    tester,
  ) async {
    // iPhone SE (1st gen): the smallest screen the app should support.
    tester.view.physicalSize = const Size(640, 1136);
    tester.view.devicePixelRatio = 2;
    addTearDown(tester.view.reset);

    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          themeModeProvider.overrideWith(
            () => ThemeModeNotifier(preferences: _MemoryThemePreferences()),
          ),
        ],
        child: MaterialApp(theme: AppTheme.light, home: const ProfilePage()),
      ),
    );

    await tester.ensureVisible(find.text('Sobre o Mercadex'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Sobre o Mercadex'));
    await tester.pumpAndSettle();

    // A RenderFlex overflow is reported as an exception and fails the test.
    expect(tester.takeException(), isNull);
    expect(find.byType(AboutSheet), findsOneWidget);

    await tester.scrollUntilVisible(
      find.textContaining('Jorge Inácio e Fernando Vieira'),
      100,
      scrollable: find.descendant(
        of: find.byType(AboutSheet),
        matching: find.byType(Scrollable),
      ),
    );
    expect(
      find.textContaining('Jorge Inácio e Fernando Vieira'),
      findsOneWidget,
    );
  });
}
