import 'package:diplom_magister/feature/onboarding/presentation/bloc/step_cubit/step_cubit.dart';
import 'package:diplom_magister/feature/onboarding/presentation/bloc/step_cubit/step_state.dart';
import 'package:diplom_magister/feature/onboarding/presentation/screens/onboarding_category_screen.dart';
import 'package:diplom_magister/feature/onboarding/presentation/screens/onboarding_init_screen.dart';
import 'package:diplom_magister/feature/onboarding/presentation/screens/onboarding_library_screen.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

class OnboardingScreen extends StatelessWidget {
  const OnboardingScreen({super.key});

  static Widget getScreen() {
    return BlocProvider<StepCubit>(
      create: (context) => StepCubit(),
      child: const OnboardingScreen(),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: BlocBuilder<StepCubit, OnboardingStepState>(
          builder: (context, state) {
            return switch (state.step) {
              OnboardingStep.init => OnboardingInitScreen.getScreen(),
              OnboardingStep.addLibrary => OnboardingLibraryScreen.getScreen(),
              OnboardingStep.addCategories =>
                OnboardingCategoryScreen.getScreen(),
            };
          },
        ),
      ),
    );
  }
}
