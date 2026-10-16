import 'package:equatable/equatable.dart';

enum OnboardingStep { init, addLibrary, addCategories }

class OnboardingStepState extends Equatable {
  final OnboardingStep step;

  const OnboardingStepState({required this.step});

  factory OnboardingStepState.init() =>
      OnboardingStepState(step: OnboardingStep.init);

  @override
  List<Object> get props => [step];
}
