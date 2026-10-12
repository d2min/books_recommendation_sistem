import 'package:bloc/bloc.dart';
import 'package:diplom_magister/feature/onboarding/presentation/bloc/step_cubit/step_state.dart';

class StepCubit extends Cubit<OnboardingStepState> {
  StepCubit() : super(OnboardingStepState.init());

  Future<void> toAddLibrary() async {
    emit(OnboardingStepState(step: OnboardingStep.addLibrary));
  }

  Future<void> toAddCategiry() async {
    emit(OnboardingStepState(step: OnboardingStep.addCategories));
  }

  Future<void> toInit() async {
    emit(OnboardingStepState(step: OnboardingStep.init));
  }
}
