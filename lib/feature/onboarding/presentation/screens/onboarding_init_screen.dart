import 'package:diplom_magister/core/widgets/buttons/main_button.dart';
import 'package:diplom_magister/core/widgets/buttons/secondary_button.dart';
import 'package:diplom_magister/feature/onboarding/presentation/bloc/step_cubit/step_cubit.dart';
import 'package:diplom_magister/feature/onboarding/presentation/bloc/step_cubit/step_state.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

class OnboardingInitScreen extends StatelessWidget {
  const OnboardingInitScreen({super.key});

  static Widget getScreen() => const OnboardingInitScreen();

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<StepCubit, OnboardingStepState>(
      builder: (context, state) {
        return Padding(
          padding: const EdgeInsets.symmetric(horizontal: 24),
          child: Center(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                const Spacer(flex: 3),
                const Text(
                  'Добро пожаловть',
                  style: TextStyle(fontSize: 28, fontWeight: FontWeight(700)),
                  textAlign: TextAlign.center,
                ),
                SizedBox(
                  height: 20,
                ),
                const Text(
                  'У вас есть домашняя библиотека книг ?',
                  style: TextStyle(fontSize: 20, fontWeight: FontWeight(700)),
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
                        BlocProvider.of<StepCubit>(context).toAddCategiry();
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
      },
    );
  }
}
