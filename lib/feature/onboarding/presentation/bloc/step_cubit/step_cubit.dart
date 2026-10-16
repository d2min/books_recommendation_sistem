import 'package:bloc/bloc.dart';
import 'package:diplom_magister/feature/onboarding/presentation/bloc/step_cubit/step_state.dart';

class StepCubit extends Cubit<OnboardingStepState> {
  StepCubit() : super(OnboardingStepState.init());

  Future<void> toAddLibrary() async {
    emit(
      state.copyWith(
        step: OnboardingStep.addLibrary,
        isLibraryStepEnabled: true,
      ),
    );
  }

  Future<void> toAddCategories({required bool skipLibrary}) async {
    emit(
      state.copyWith(
        step: OnboardingStep.addCategories,
        isLibraryStepEnabled: !skipLibrary,
      ),
    );
  }

  void goBack() {
    final previousStep = switch (state.step) {
      OnboardingStep.init => OnboardingStep.init,
      OnboardingStep.addLibrary => OnboardingStep.init,
      OnboardingStep.addCategories =>
        state.isLibraryStepEnabled
            ? OnboardingStep.addLibrary
            : OnboardingStep.init,
    };

    if (previousStep != state.step) {
      emit(state.copyWith(step: previousStep));
    }
  }

  void selectBooks(List<String> books) {
    emit(state.copyWith(selectedBooks: List.unmodifiable(books)));
  }

  void addBook(String book) {
    if (state.selectedBooks.contains(book)) {
      return;
    }

    emit(state.copyWith(selectedBooks: [...state.selectedBooks, book]));
  }

  void removeBook(String book) {
    final newBooks = state.selectedBooks.where((item) => item != book).toList();
    emit(state.copyWith(selectedBooks: newBooks));
  }
}
