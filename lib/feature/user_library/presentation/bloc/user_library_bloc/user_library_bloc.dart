import 'package:bloc/bloc.dart';
import 'package:diplom_magister/feature/user_library/domain/usecase/complete_book_use_case.dart';
import 'package:diplom_magister/feature/user_library/domain/usecase/get_user_library_books_use_case.dart';
import 'package:diplom_magister/feature/user_library/domain/usecase/move_book_to_reading_use_case.dart';
import 'package:diplom_magister/feature/user_library/domain/usecase/update_book_rating_use_case.dart';
import 'package:diplom_magister/feature/user_library/presentation/bloc/user_library_bloc/user_library_event.dart';
import 'package:diplom_magister/feature/user_library/presentation/bloc/user_library_bloc/user_library_state.dart';

class UserLibraryBloc extends Bloc<UserLibraryEvent, UserLibraryState> {
  final GetUserLibraryBooksUseCase getBooksUseCase;
  final MoveBookToReadingUseCase moveBookToReadingUseCase;
  final CompleteBookUseCase completeBookUseCase;
  final UpdateBookRatingUseCase updateBookRatingUseCase;

  UserLibraryBloc({
    required this.getBooksUseCase,
    required this.moveBookToReadingUseCase,
    required this.completeBookUseCase,
    required this.updateBookRatingUseCase,
  }) : super(const UserLibraryState.loading()) {
    on<UserLibraryEventLoad>(_onLoadBooks);
    on<UserLibraryEventMoveToReading>(_onMoveBookToReading);
    on<UserLibraryCompleteBookEvent>(_onCompleteBook);
    on<UserLibraryEventUpdateRating>(_onUpdateBookRating);
  }

  Future<void> _onLoadBooks(
    UserLibraryEventLoad event,
    Emitter<UserLibraryState> emit,
  ) async {
    emit(const UserLibraryState.loading());

    try {
      final books = await getBooksUseCase();

      emit(UserLibraryState.loaded(books: books));
    } catch (error) {
      emit(UserLibraryState.error(message: error.toString()));
    }
  }

  Future<void> _onMoveBookToReading(
    UserLibraryEventMoveToReading event,
    Emitter<UserLibraryState> emit,
  ) async {
    try {
      await moveBookToReadingUseCase(bookId: event.bookId);
      final books = await getBooksUseCase();

      emit(UserLibraryState.loaded(books: books));
    } catch (error) {
      emit(UserLibraryState.error(message: error.toString()));
    }
  }

  Future<void> _onCompleteBook(
    UserLibraryCompleteBookEvent event,
    Emitter<UserLibraryState> emit,
  ) async {
    try {
      await completeBookUseCase(
        bookId: event.bookId,
        rating: event.rating,
      );
      final books = await getBooksUseCase();

      emit(UserLibraryState.loaded(books: books));
    } catch (error) {
      emit(UserLibraryState.error(message: error.toString()));
    }
  }

  Future<void> _onUpdateBookRating(
    UserLibraryEventUpdateRating event,
    Emitter<UserLibraryState> emit,
  ) async {
    try {
      await updateBookRatingUseCase(
        bookId: event.bookId,
        rating: event.rating,
      );
      final books = await getBooksUseCase();

      emit(UserLibraryState.loaded(books: books));
    } catch (error) {
      emit(UserLibraryState.error(message: error.toString()));
    }
  }
}
