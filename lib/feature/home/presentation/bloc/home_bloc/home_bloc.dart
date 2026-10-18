import 'package:bloc/bloc.dart';
import 'package:diplom_magister/feature/home/domain/usecase/get_home_books_use_case.dart';
import 'package:diplom_magister/feature/home/presentation/bloc/home_bloc/home_event.dart';
import 'package:diplom_magister/feature/home/presentation/bloc/home_bloc/home_state.dart';

class HomeBloc extends Bloc<HomeEvent, HomeState> {
  final GetHomeBooksUseCase getHomeBooksUseCase;

  HomeBloc({
    required this.getHomeBooksUseCase,
  }) : super(HomeState.loading()) {
    on<HomeEventLoad>(loadBooks);
  }

  Future<void> loadBooks(
    HomeEventLoad event,
    Emitter emit,
  ) async {
    emit(HomeState.loading());

    try {
      final books = await getHomeBooksUseCase();

      emit(HomeState.loaded(books: books));
    } catch (error) {
      emit(HomeState.error(message: error.toString()));
    }
  }
}
