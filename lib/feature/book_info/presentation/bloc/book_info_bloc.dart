import 'package:diplom_magister/feature/book_info/domain/usecase/get_book_info_user_case.dart';
import 'package:diplom_magister/feature/book_info/presentation/bloc/book_info_event.dart';
import 'package:diplom_magister/feature/book_info/presentation/bloc/book_info_state.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

class BookInfoBloc extends Bloc<BookInfoEvent, BookInfoState> {
  final GetBookInfoUserCase getBookInfoUserCase;

  BookInfoBloc({required this.getBookInfoUserCase})
    : super(BookInfoState.loading()) {
    on<BookInfoEventLoad>(onLoad);
    on<BookInfoEventAddToLibrary>(addToLibrary);
    on<BookInfoEventSetRate>(setRate);
  }

  Future<void> onLoad(
    BookInfoEventLoad event,
    Emitter<BookInfoState> emit,
  ) async {
    emit(BookInfoState.loading());

    try {
      final book = await getBookInfoUserCase();

      emit(BookInfoState.loaded(book: book));
    } catch (error) {
      emit(BookInfoState.error(message: error.toString()));
    }
  }

  Future<void> addToLibrary(
    BookInfoEventAddToLibrary event,
    Emitter<BookInfoState> emit,
  ) async {
    emit(BookInfoState.loading());
  }

  Future<void> setRate(
    BookInfoEventSetRate event,
    Emitter<BookInfoState> emit,
  ) async {
    emit(BookInfoState.loading());
  }
}
