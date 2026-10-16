// This is a basic Flutter widget test.
//
// To perform an interaction with a widget in your test, use the WidgetTester
// utility in the flutter_test package. For example, you can send tap and scroll
// gestures. You can also use WidgetTester to find child widgets in the widget
// tree, read text, and verify that the values of widget properties are correct.

import 'package:flutter_test/flutter_test.dart';
import 'package:diplom_magister/main.dart';

void main() {
  testWidgets('onboarding opens category selection', (
    WidgetTester tester,
  ) async {
    await tester.pumpWidget(const MyApp());
    await tester.pumpAndSettle();

    expect(find.text('Добро пожаловть'), findsOneWidget);

    await tester.tap(find.text('Пока нет'));
    await tester.pumpAndSettle();

    expect(find.text('Что вам интересно?'), findsOneWidget);
  });
}
