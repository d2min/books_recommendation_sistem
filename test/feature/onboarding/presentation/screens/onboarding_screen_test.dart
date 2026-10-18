import 'package:diplom_magister/core/di/di_container.dart';
import 'package:diplom_magister/core/di/di_register.dart';
import 'package:diplom_magister/feature/home/presentation/screens/home_screen.dart';
import 'package:diplom_magister/feature/onboarding/presentation/bloc/step_cubit/step_cubit.dart';
import 'package:diplom_magister/feature/onboarding/presentation/screens/onboarding_screen.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import 'mock.dart';
import '../../../../core/get_test_widget.dart';

void main() {
  Future<void> pumpOnboarding(WidgetTester tester) async {
    final router = GoRouter(
      initialLocation: '/onboarding',
      routes: [
        GoRoute(
          path: '/onboarding',
          builder: (context, state) => const OnboardingScreen(),
        ),
        GoRoute(
          path: '/',
          builder: (context, state) => HomeScreen.getScreen(),
        ),
        GoRoute(
          path: '/home',
          builder: (context, state) => HomeScreen.getScreen(),
        ),
      ],
    );
    addTearDown(router.dispose);
    await tester.pumpWidget(
      Provider<DiContainer>(
        create: (_) => DiRegister.initRegister(),
        child: getTestWidget(
          child: const OnboardingScreen(),
          blocs: [BlocProvider<StepCubit>(create: (_) => StepCubit())],
          routerConfig: router,
        ),
      ),
    );
    await tester.pumpAndSettle();
  }

  testWidgets(
    'начинает онбординг и переходит к выбору категорий без библиотеки',
    (
      tester,
    ) async {
      await pumpOnboarding(tester);

      expect(find.text('Добро пожаловть'), findsOneWidget);
      expect(
        find.text('У вас есть домашняя библиотека книг ?'),
        findsOneWidget,
      );

      await tester.tap(find.text('Пока нет'));
      await tester.pumpAndSettle();

      expect(find.text('Что вам интересно?'), findsOneWidget);
      expect(find.text('Добро пожаловть'), findsNothing);
      final state = BlocProvider.of<StepCubit>(
        tester.element(find.byType(OnboardingScreen)),
      ).state;
      expect(state.steps.length, 3);
      expect(state.isLibraryStepEnabled, isFalse);
    },
  );

  testWidgets(
    'выбор добавления книг открывает библиотеку, кнопка назад возвращает к началу',
    (tester) async {
      await pumpOnboarding(tester);

      await tester.tap(find.text('Конечно'));
      await tester.pumpAndSettle();

      expect(find.text('Добавлено книг: 0'), findsOneWidget);
      expect(find.text('Пока ничего не добавлено'), findsOneWidget);
      expect(
        tester
            .widget<ElevatedButton>(
              find.widgetWithText(ElevatedButton, 'Продолжить'),
            )
            .onPressed,
        isNull,
      );

      await tester.tap(find.byIcon(Icons.arrow_back_ios_new_rounded));
      await tester.pumpAndSettle();

      expect(find.text('Добро пожаловть'), findsOneWidget);
    },
  );

  testWidgets('ищет книги без учёта регистра и добавляет выбранную книгу', (
    tester,
  ) async {
    await pumpOnboarding(tester);
    await tester.tap(find.text('Конечно'));
    await tester.pumpAndSettle();

    await tester.tap(find.byType(TextField));
    await tester.enterText(find.byType(TextField), 'ВОЙНА И МИР');
    await tester.pumpAndSettle();
    await tester.tap(find.text('Война и мир').last);
    await tester.pumpAndSettle();

    expect(find.text('Добавлено книг: 1'), findsOneWidget);
    expect(find.text('Война и мир'), findsOneWidget);
    expect(
      tester.widget<TextField>(find.byType(TextField)).controller!.text,
      isEmpty,
    );

    await tester.tap(find.byType(TextField));
    await tester.enterText(find.byType(TextField), 'ВОЙНА И МИР');
    await tester.pumpAndSettle();

    expect(find.byType(Autocomplete<String>), findsOneWidget);

    await tester.tap(find.text('Продолжить'));
    await tester.pumpAndSettle();

    expect(find.text('Что вам интересно?'), findsOneWidget);
  });

  testWidgets('пять добавленных книг переводят к выбору категорий', (
    tester,
  ) async {
    const books = [
      'Война и мир',
      'Мастер и Маргарита',
      '1984',
      'Гарри Поттер и философский камень',
      'Гарри Поттер и кубок огня',
    ];
    await pumpOnboarding(tester);
    await tester.tap(find.text('Конечно'));
    await tester.pumpAndSettle();

    for (final book in books) {
      await tester.tap(find.byType(TextField));
      await tester.enterText(find.byType(TextField), book);
      await tester.pumpAndSettle();
      await tester.tap(find.text(book).last);
      await tester.pumpAndSettle();
    }

    expect(find.text('Добавлено книг: 5'), findsOneWidget);
    expect(
      tester
          .widget<ElevatedButton>(
            find.widgetWithText(ElevatedButton, 'Продолжить'),
          )
          .onPressed,
      isNotNull,
    );

    await tester.tap(find.text('Продолжить'));
    await tester.pumpAndSettle();

    expect(find.text('Что вам интересно?'), findsOneWidget);
  });

  testWidgets(
    'показывают последние шесть',
    (
      tester,
    ) async {
      await pumpOnboarding(tester);
      await tester.tap(find.text('Конечно'));
      await tester.pumpAndSettle();

      for (final book in books) {
        await tester.tap(find.byType(TextField));
        await tester.enterText(find.byType(TextField), book);
        await tester.pumpAndSettle();
        await tester.tap(find.text(book).last);
        await tester.pumpAndSettle();
      }

      expect(find.text('Добавлено книг: 7'), findsOneWidget);
    },
  );

  testWidgets(
    'для продолжения нужно выбрать четыре жанра, выбор можно отменить',
    (tester) async {
      await pumpOnboarding(tester);
      await tester.tap(find.text('Пока нет'));
      await tester.pumpAndSettle();

      expect(
        tester
            .widget<ElevatedButton>(
              find.widgetWithText(ElevatedButton, 'Продолжить'),
            )
            .onPressed,
        isNull,
      );

      for (final genre in ['Фантастика', 'Детектив', 'Роман']) {
        await tester.tap(find.text(genre));
        await tester.pumpAndSettle();
      }
      expect(
        tester
            .widget<ElevatedButton>(
              find.widgetWithText(ElevatedButton, 'Продолжить'),
            )
            .onPressed,
        isNull,
      );

      await tester.tap(find.text('История'));
      await tester.pumpAndSettle();

      expect(
        tester
            .widget<ElevatedButton>(
              find.widgetWithText(ElevatedButton, 'Продолжить'),
            )
            .onPressed,
        isNotNull,
      );

      await tester.tap(find.text('История'));
      await tester.pumpAndSettle();

      expect(
        tester
            .widget<ElevatedButton>(
              find.widgetWithText(ElevatedButton, 'Продолжить'),
            )
            .onPressed,
        isNull,
      );

      await tester.tap(find.text('История'));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Продолжить'));
      await tester.pumpAndSettle();

      expect(find.text('Жанры сохранены'), findsOneWidget);
    },
  );

  testWidgets(
    'кнопка назад из выбора категорий возвращает к началу онбординга',
    (
      tester,
    ) async {
      await pumpOnboarding(tester);
      await tester.tap(find.text('Пока нет'));
      await tester.pumpAndSettle();

      await tester.tap(find.byIcon(Icons.arrow_back_ios_new_rounded));
      await tester.pumpAndSettle();

      expect(find.text('Добро пожаловть'), findsOneWidget);
    },
  );

  testWidgets(
    'назад из категорий после добавления книг возвращает к библиотеке с выбором',
    (tester) async {
      await pumpOnboarding(tester);
      await tester.tap(find.text('Конечно'));
      await tester.pumpAndSettle();

      await tester.tap(find.byType(TextField));
      await tester.enterText(find.byType(TextField), 'Война и мир');
      await tester.pumpAndSettle();
      await tester.tap(find.text('Война и мир').last);
      await tester.pumpAndSettle();
      await tester.tap(find.text('Продолжить'));
      await tester.pumpAndSettle();

      expect(find.text('Что вам интересно?'), findsOneWidget);
      final state = BlocProvider.of<StepCubit>(
        tester.element(find.byType(OnboardingScreen)),
      ).state;
      expect(state.steps.length, 3);
      expect(state.isLibraryStepEnabled, isTrue);

      await tester.tap(find.byIcon(Icons.arrow_back_ios_new_rounded));
      await tester.pumpAndSettle();

      expect(find.text('Добавлено книг: 1'), findsOneWidget);
      expect(find.text('Война и мир'), findsOneWidget);
    },
  );
}
