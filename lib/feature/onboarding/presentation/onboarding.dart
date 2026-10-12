import 'package:diplom_magister/feature/onboarding/presentation/bloc/step_cubit/step_cubit.dart';
import 'package:diplom_magister/feature/onboarding/presentation/bloc/step_cubit/step_state.dart';
import 'package:diplom_magister/feature/onboarding/presentation/pages/onboarding_category_page.dart';
import 'package:diplom_magister/feature/onboarding/presentation/pages/onboarding_init_page.dart';
import 'package:diplom_magister/feature/onboarding/presentation/pages/onboarding_library_page.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

class Onboarding extends StatelessWidget {
  const Onboarding({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: BlocProvider<StepCubit>(
          create: (context) => StepCubit(),
          child: BlocBuilder<StepCubit, OnboardingStepState>(
            builder: (context, state) {
              return switch (state.step) {
                OnboardingStep.init => OnboardingInitPage(),
                OnboardingStep.addLibrary => OnboardingLibraryPage(),
                OnboardingStep.addCategories => OnboardingCategoryPage(),
              };
            },
          ),
        ),
      ),
    );
  }
}
