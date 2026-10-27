import 'package:diplom_magister/core/style/app_text_styles.dart';
import 'package:diplom_magister/core/widgets/buttons/main_button.dart';
import 'package:diplom_magister/core/widgets/buttons/secondary_button.dart';
import 'package:diplom_magister/feature/onboarding/presentation/bloc/step_cubit/step_cubit.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

class OnboardingInitScreen extends StatelessWidget {
  const OnboardingInitScreen({super.key});

  static Widget getScreen() => const OnboardingInitScreen();

  @override
  Widget build(BuildContext context) {
    final textTheme = Theme.of(context).textTheme;

    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 24),
      child: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Spacer(flex: 3),
            Text(
              'Добро пожаловть',
              style: textTheme.headlineMediumBold,
              textAlign: TextAlign.center,
            ),
            SizedBox(
              height: 20,
            ),
            Text(
              'У вас есть домашняя библиотека книг ?',
              style: textTheme.title20Bold,
              textAlign: TextAlign.center,
            ),
            const Spacer(flex: 3),
            Row(
              children: [
                MainButton(
                  onPressed: () {
                    BlocProvider.of<StepCubit>(context).toAddLibrary();
                  },
                  text: 'Конечно',
                ),
              ],
            ),
            const SizedBox(height: 20),
            Row(
              children: [
                SecondaryButton(
                  onPressed: () {
                    BlocProvider.of<StepCubit>(context)
                        .toAddCategories(skipLibrary: true);
                  },
                  text: 'Пока нет',
                ),
              ],
            ),
            const Spacer(flex: 1),
          ],
        ),
      ),
    );
  }
}
