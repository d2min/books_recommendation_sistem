import 'package:diplom_magister/core/di/di_container.dart';
import 'package:diplom_magister/core/di/di_register.dart';
import 'package:diplom_magister/feature/home/presentation/screens/home_screen.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:provider/provider.dart';

import '../../../../core/get_test_widget.dart';

void main() {
  Widget buildHomeScreen() {
    return Provider<DiContainer>(
      create: (_) => DiRegister.initRegister(),
      child: getTestWidget(child: HomeScreen.getScreen()),
    );
  }

  testWidgets('shows greeting, subtitle and the first book card', (
    tester,
  ) async {
    await tester.pumpWidget(buildHomeScreen());
    await tester.pumpAndSettle();

    expect(find.text('Подходящие новинки недели'), findsOneWidget);
    expect(find.text('Краткая история почти всего на свете'), findsOneWidget);
    expect(find.text('Билл Брайсон'), findsOneWidget);
    expect(find.text('Научпоп'), findsOneWidget);
    expect(find.byType(PageView), findsOneWidget);
    expect(find.byIcon(Icons.menu_book_rounded), findsOneWidget);
    expect(find.byKey(const ValueKey('book-carousel-dot-0')), findsOneWidget);
    expect(find.byKey(const ValueKey('book-carousel-dot-1')), findsOneWidget);
    expect(find.byKey(const ValueKey('book-carousel-dot-2')), findsOneWidget);

    final pageView = tester.widget<PageView>(find.byType(PageView));
    expect(pageView.controller!.viewportFraction, 1);
  });

  testWidgets('supports swiping and dot navigation without wrapping', (
    tester,
  ) async {
    await tester.pumpWidget(buildHomeScreen());
    await tester.pumpAndSettle();

    await tester.drag(find.byType(PageView), const Offset(-500, 0));
    await tester.pumpAndSettle();
    expect(find.text('Там, где раки поют'), findsOneWidget);

    await tester.tap(find.byKey(const ValueKey('book-carousel-dot-2')));
    await tester.pumpAndSettle();
    expect(find.text('Завтра, и завтра, и завтра'), findsOneWidget);

    final pageView = tester.widget<PageView>(find.byType(PageView));
    await tester.drag(find.byType(PageView), const Offset(-500, 0));
    await tester.pumpAndSettle();
    expect(pageView.controller!.page, 2);
    expect(find.text('Завтра, и завтра, и завтра'), findsOneWidget);
  });
}
