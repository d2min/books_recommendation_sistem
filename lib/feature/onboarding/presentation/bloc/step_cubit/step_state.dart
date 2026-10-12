enum OnboardingStep { init, addLibrary, addCategories }

class OnboardingStepState {
  final OnboardingStep step;

  const OnboardingStepState({required this.step});

  factory OnboardingStepState.init() =>
      OnboardingStepState(step: OnboardingStep.init);
}
