import 'package:diplom_magister/feature/book_info/domain/entities/book_info_entity.dart';
import 'package:diplom_magister/feature/book_info/presentation/widgets/book_info_cover.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'book_info_screen_mock.dart';

void main() {
  testWidgets('renders the datasource mock details and actions', (
    tester,
  ) async {
    await tester.pumpWidget(bookInfoScreenTestApp());
    await tester.pumpAndSettle();

    expect(find.text('История громкой девочки'), findsOneWidget);
    expect(find.text('Хоррор'), findsOneWidget);
    expect(find.text('Дата публикации'), findsOneWidget);
    expect(find.text('20.09.2026'), findsOneWidget);
    expect(find.text('Рейтинг'), findsOneWidget);
    expect(find.text('2.4'), findsOneWidget);
    expect(find.text('Добавить в библиотеку'), findsOneWidget);
    expect(find.byIcon(Icons.star_rounded), findsOneWidget);
  });

  testWidgets('uses themed fallback when the cover url is empty', (
    tester,
  ) async {
    const BookInfoEntity book = BookInfoEntity(
      title: 'Книга без обложки',
      category: 'Роман',
      author: 'Автор',
      publishDate: '12.03.2024',
      text: 'Описание книги',
      rating: 4.5,
    );

    await tester.pumpWidget(
      MaterialApp(home: BookInfoCover(book: book)),
    );

    final Finder fallbackFinder = find.byKey(
      const ValueKey('book-info-cover-fallback'),
    );
    final ColoredBox fallback = tester.widget(fallbackFinder);
    final BuildContext context = tester.element(fallbackFinder);

    expect(
      fallback.color,
      Theme.of(context).colorScheme.surfaceContainerHighest,
    );
  });

  testWidgets('renders a network image when a cover url is provided', (
    tester,
  ) async {
    const BookInfoEntity book = BookInfoEntity(
      title: 'Книга с обложкой',
      category: 'Роман',
      author: 'Автор',
      publishDate: '12.03.2024',
      text: 'Описание книги',
      rating: 4.5,
      coverUrl: 'https://example.com/cover.png',
    );

    await tester.pumpWidget(
      MaterialApp(home: BookInfoCover(book: book)),
    );
    await tester.pump();

    expect(find.byKey(const ValueKey('book-info-cover-image')), findsOneWidget);
  });

  testWidgets('description uses a fixed line limit and ellipsis', (
    tester,
  ) async {
    await tester.pumpWidget(bookInfoScreenTestApp());
    await tester.pumpAndSettle();

    final Text description = tester.widget(
      find.byKey(const ValueKey('book-info-description')),
    );

    expect(description.maxLines, 10);
    expect(description.overflow, TextOverflow.ellipsis);
  });

  testWidgets('both action buttons have equal heights and accept taps', (
    tester,
  ) async {
    await tester.pumpWidget(bookInfoScreenTestApp());
    await tester.pumpAndSettle();

    final Finder addButton = find.byKey(const ValueKey('book-info-add-button'));
    final Finder rateButton = find.byKey(
      const ValueKey('book-info-rate-button'),
    );
    final Size addButtonSize = tester.getSize(addButton);
    final Size rateButtonSize = tester.getSize(rateButton);

    expect(addButtonSize.height, rateButtonSize.height);
    await tester.tap(addButton);
    await tester.tap(rateButton);
    await tester.pump();
  });
}
