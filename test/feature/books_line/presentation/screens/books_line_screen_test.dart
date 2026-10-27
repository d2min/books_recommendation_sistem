import 'package:diplom_magister/core/widgets/buttons/main_button.dart';
import 'package:diplom_magister/core/widgets/buttons/secondary_button.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'books_line_screen_mock.dart';

void main() {
  testWidgets('opens with the first datasource book', (tester) async {
    final repository = FakeBooksLineRepository();

    await tester.pumpWidget(booksLineTestApp(repository: repository));
    await tester.pumpAndSettle();

    expect(find.text('Первая книга'), findsOneWidget);
    expect(find.text('Вторая книга'), findsNothing);
  });

  testWidgets('renders book details and datasource background color', (
    tester,
  ) async {
    await tester.pumpWidget(
      booksLineTestApp(repository: FakeBooksLineRepository()),
    );
    await tester.pumpAndSettle();

    expect(find.text('Первая книга'), findsOneWidget);
    expect(find.text('Автор первой книги'), findsOneWidget);
    expect(find.text('2020'), findsOneWidget);
    expect(find.text('4.7'), findsOneWidget);
    final BuildContext cardContext = tester.element(
      find.byKey(const ValueKey('books-line-book-card')),
    );
    final Color expectedBackgroundColor = Theme.of(cardContext)
        .colorScheme
        .primary;

    expect(
      find.byWidgetPredicate(
        (widget) =>
            widget is ColoredBox && widget.color == expectedBackgroundColor,
      ),
      findsOneWidget,
    );
  });

  testWidgets('main action swipes right and advances the book', (tester) async {
    final repository = FakeBooksLineRepository();

    await tester.pumpWidget(booksLineTestApp(repository: repository));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Хочу прочитать'));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 120));

    final Transform swipeTransform = tester.widget(
      find.byKey(const ValueKey('books-line-swipe-transform')),
    );
    expect(swipeTransform.transform.getTranslation().x, greaterThan(0));
    expect(find.byKey(const ValueKey('books-line-glow')), findsOneWidget);
    expect(repository.receivedStatuses, [true]);
    expect(
      tester
          .widget<ElevatedButton>(
            find.widgetWithText(
              ElevatedButton,
              'Не интересно',
            ),
          )
          .onPressed,
      isNull,
    );

    await tester.pumpAndSettle();

    expect(find.text('Вторая книга'), findsOneWidget);
  });

  testWidgets('secondary action swipes left and advances the book', (
    tester,
  ) async {
    final repository = FakeBooksLineRepository();

    await tester.pumpWidget(booksLineTestApp(repository: repository));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Не интересно'));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 120));

    final Transform swipeTransform = tester.widget(
      find.byKey(const ValueKey('books-line-swipe-transform')),
    );
    expect(swipeTransform.transform.getTranslation().x, lessThan(0));
    expect(find.byKey(const ValueKey('books-line-glow')), findsOneWidget);
    expect(repository.receivedStatuses, [false]);
    expect(
      tester
          .widget<ElevatedButton>(
            find.widgetWithText(
              ElevatedButton,
              'Хочу прочитать',
            ),
          )
          .onPressed,
      isNull,
    );

    await tester.pumpAndSettle();

    expect(find.text('Вторая книга'), findsOneWidget);
  });

  testWidgets('glow is visible only while the swipe animation runs', (
    tester,
  ) async {
    await tester.pumpWidget(
      booksLineTestApp(repository: FakeBooksLineRepository()),
    );
    await tester.pumpAndSettle();

    expect(find.byKey(const ValueKey('books-line-glow')), findsNothing);

    await tester.tap(find.text('Хочу прочитать'));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 120));
    expect(find.byKey(const ValueKey('books-line-glow')), findsOneWidget);

    await tester.pumpAndSettle();
    expect(find.byKey(const ValueKey('books-line-glow')), findsNothing);
  });

  testWidgets('shows the empty recommendation placeholder after last book', (
    tester,
  ) async {
    await tester.pumpWidget(
      booksLineTestApp(repository: FakeBooksLineRepository()),
    );
    await tester.pumpAndSettle();

    await tester.tap(find.text('Хочу прочитать'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Не интересно'));
    await tester.pumpAndSettle();

    expect(
      find.text(
        'Пока рекомендаций нет, попробуйте добавить новые книги в библиотеку',
      ),
      findsOneWidget,
    );
    expect(find.byType(MainButton), findsNothing);
    expect(find.byType(SecondaryButton), findsNothing);
  });
}
