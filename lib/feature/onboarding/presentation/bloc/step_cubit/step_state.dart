import 'package:equatable/equatable.dart';

enum OnboardingStep { init, addLibrary, addCategories }

class OnboardingStepState extends Equatable {
  final OnboardingStep step;
  final List<OnboardingStep> steps;
  final bool isLibraryStepEnabled;
  final List<String> selectedBooks;

  const OnboardingStepState({
    required this.step,
    this.steps = const [
      OnboardingStep.init,
      OnboardingStep.addLibrary,
      OnboardingStep.addCategories,
    ],
    this.isLibraryStepEnabled = true,
    this.selectedBooks = const [],
  });

  factory OnboardingStepState.init() => const OnboardingStepState(
    step: OnboardingStep.init,
    steps: [
      OnboardingStep.init,
      OnboardingStep.addLibrary,
      OnboardingStep.addCategories,
    ],
    isLibraryStepEnabled: true,
    selectedBooks: [],
  );

  OnboardingStepState copyWith({
    OnboardingStep? step,
    List<OnboardingStep>? steps,
    bool? isLibraryStepEnabled,
    List<String>? selectedBooks,
  }) {
    return OnboardingStepState(
      step: step ?? this.step,
      steps: steps ?? this.steps,
      isLibraryStepEnabled: isLibraryStepEnabled ?? this.isLibraryStepEnabled,
      selectedBooks: selectedBooks ?? this.selectedBooks,
    );
  }

  @override
  List<Object> get props => [step, steps, isLibraryStepEnabled, selectedBooks];
}
