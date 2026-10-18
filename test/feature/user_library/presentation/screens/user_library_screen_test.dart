import 'package:diplom_magister/core/di/di_container.dart';
import 'package:diplom_magister/core/di/di_register.dart';
import 'package:diplom_magister/feature/user_library/presentation/screens/user_library_screen.dart';
import 'package:diplom_magister/feature/user_library/presentation/widgets/book_list_item.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:provider/provider.dart';

import '../../../../core/get_test_widget.dart';

void main() {
  Widget buildUserLibrary() {
    return Provider<DiContainer>(
      create: (_) => DiRegister.initRegister(),
      child: getTestWidget(child: UserLibraryScreen.getScreen()),
    );
  }

  testWidgets('tabs filter books by status and show empty states', (
    tester,
  ) async {
    await tester.pumpWidget(buildUserLibrary());
    await tester.pumpAndSettle();

    expect(find.text('Вы пока ничего не читаете'), findsOneWidget);

    await tester.tap(find.text('Хочу'));
    await tester.pumpAndSettle();
    expect(find.text('Мастер и Маргарита'), findsOneWidget);
    expect(find.text('Дюна'), findsOneWidget);
    expect(find.text('Преступление и наказание'), findsOneWidget);

    await tester.tap(find.text('Прочитано'));
    await tester.pumpAndSettle();
    expect(find.text('Прочитанных книг пока нет'), findsOneWidget);
  });

  testWidgets('long press moves a book through reading to completed', (
    tester,
  ) async {
    await tester.pumpWidget(buildUserLibrary());
    await tester.pumpAndSettle();

    await tester.tap(find.text('Хочу'));
    await tester.pumpAndSettle();
    await tester.longPress(find.text('Дюна'));
    await tester.pumpAndSettle();

    expect(find.text('Вы уже читаете?'), findsOneWidget);
    await tester.tap(find.byKey(const ValueKey('start-reading-confirm')));
    await tester.pumpAndSettle();
    expect(find.text('Дюна'), findsNothing);

    await tester.tap(find.text('Читаю'));
    await tester.pumpAndSettle();
    expect(find.text('Дюна'), findsOneWidget);

    final press = await tester.startGesture(
      tester.getCenter(find.text('Дюна')),
    );
    await tester.pump(const Duration(milliseconds: 200));
    expect(
      tester.widget<BookListItem>(find.byType(BookListItem)).isHighlighted,
      isTrue,
    );
    expect(find.text('Прочитал'), findsNothing);

    await tester.pump(const Duration(milliseconds: 400));
    expect(find.text('Прочитал'), findsOneWidget);
    await press.up();
    await tester.pumpAndSettle();

    final completeButton = tester.widget<TextButton>(
      find.byKey(const ValueKey('complete-reading-confirm')),
    );
    expect(completeButton.onPressed, isNull);
    expect(
      tester.widget<BookListItem>(find.byType(BookListItem)).isHighlighted,
      isFalse,
    );

    await tester.tap(find.byKey(const ValueKey('rating-star-4')));
    await tester.pumpAndSettle();
    expect(
      tester
          .widget<TextButton>(
            find.byKey(const ValueKey('complete-reading-confirm')),
          )
          .onPressed,
      isNotNull,
    );

    await tester.tap(find.byKey(const ValueKey('complete-reading-cancel')));
    await tester.pumpAndSettle();
    expect(find.text('Дюна'), findsOneWidget);
    expect(
      tester.widget<BookListItem>(find.byType(BookListItem)).isHighlighted,
      isFalse,
    );

    await tester.longPress(find.text('Дюна'));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const ValueKey('rating-star-4')));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const ValueKey('complete-reading-confirm')));
    await tester.pumpAndSettle();

    expect(find.text('Дюна'), findsNothing);
    await tester.tap(find.text('Прочитано'));
    await tester.pumpAndSettle();
    expect(find.text('Дюна'), findsOneWidget);
    expect(find.byIcon(Icons.star), findsNWidgets(4));
    expect(find.byIcon(Icons.star_border), findsOneWidget);

    await tester.longPress(find.text('Дюна'));
    await tester.pumpAndSettle();
    expect(find.text('Сохранить'), findsOneWidget);
    expect(
      tester
          .widget<TextButton>(
            find.byKey(const ValueKey('complete-reading-confirm')),
          )
          .onPressed,
      isNotNull,
    );

    await tester.tap(find.byKey(const ValueKey('rating-star-2')));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const ValueKey('complete-reading-confirm')));
    await tester.pumpAndSettle();

    expect(find.byIcon(Icons.star), findsNWidgets(2));
    expect(find.byIcon(Icons.star_border), findsNWidgets(3));
  });
}
