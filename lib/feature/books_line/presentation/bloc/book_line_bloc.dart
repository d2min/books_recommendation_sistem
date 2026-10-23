import 'package:diplom_magister/feature/books_line/domain/entities/book_line_entity.dart';
import 'package:diplom_magister/feature/books_line/domain/usecase/get_books_line_usecase.dart';
import 'package:diplom_magister/feature/books_line/domain/usecase/get_more_books_line_usecase.dart';
import 'package:diplom_magister/feature/books_line/domain/usecase/post_status_books_line_usercase.dart';
import 'package:diplom_magister/feature/books_line/presentation/bloc/book_line_event.dart';
import 'package:diplom_magister/feature/books_line/presentation/bloc/book_line_state.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

class BooksLineBloc extends Bloc<BooksLineEvent, BooksLineState> {
  final GetBooksLineUsecase getBooksLineUsecase;
  final GetMoreBooksLineUsecase getMoreBooksLineUsecase;
  final PostStatusBooksLineUsecase postStatusBooksLineUsecase;

  BooksLineBloc({
    required this.getBooksLineUsecase,
    required this.getMoreBooksLineUsecase,
    required this.postStatusBooksLineUsecase,
  }) : super(BooksLineState.loading()) {
    on<BooksLineEventLoad>(onLoad);
    on<BooksLineEventLoadMore>(onLoadMore);
    on<BooksLineEventSetStatus>(onSetStatus);
    on<BooksLineEventAnimationCompleted>(onAnimationCompleted);
  }

  Future<void> onLoad(
    BooksLineEventLoad event,
    Emitter<BooksLineState> emit,
  ) async {
    emit(BooksLineState.loading());

    try {
      final List<BookLineEntity> books = await getBooksLineUsecase();

      emit(BooksLineState.loaded(books: books));
    } catch (error) {
      emit(BooksLineState.error(message: error.toString()));
    }
  }

  Future<void> onLoadMore(
    BooksLineEventLoadMore event,
    Emitter<BooksLineState> emit,
  ) async {
    final currentState = state;

    if (currentState is! BooksLineStateLoaded || currentState.isAnimating) {
      return;
    }

    try {
      final List<BookLineEntity> moreBooks = await getMoreBooksLineUsecase();

      emit(
        BooksLineState.loaded(
          books: [...currentState.books, ...moreBooks],
          currentIndex: currentState.currentIndex,
        ),
      );
    } catch (error) {
      emit(BooksLineState.error(message: error.toString()));
    }
  }

  Future<void> onSetStatus(
    BooksLineEventSetStatus event,
    Emitter<BooksLineState> emit,
  ) async {
    final currentState = state;

    if (currentState is! BooksLineStateLoaded ||
        currentState.currentBook == null ||
        currentState.isAnimating) {
      return;
    }

    emit(
      currentState.copyWith(
        isAnimating: true,
        swipeDirection: event.isInterested
            ? BooksLineSwipeDirection.right
            : BooksLineSwipeDirection.left,
      ),
    );

    try {
      await postStatusBooksLineUsecase(isInterested: event.isInterested);
    } catch (error) {
      emit(BooksLineState.error(message: error.toString()));
    }
  }

  Future<void> onAnimationCompleted(
    BooksLineEventAnimationCompleted event,
    Emitter<BooksLineState> emit,
  ) async {
    final currentState = state;

    if (currentState is! BooksLineStateLoaded || !currentState.isAnimating) {
      return;
    }

    final int nextIndex = currentState.currentIndex + 1;

    if (nextIndex < currentState.books.length) {
      emit(
        currentState.copyWith(
          currentIndex: nextIndex,
          isAnimating: false,
          clearSwipeDirection: true,
        ),
      );
      return;
    }

    emit(BooksLineState.loading());

    try {
      final List<BookLineEntity> moreBooks = await getMoreBooksLineUsecase();

      emit(BooksLineState.loaded(books: moreBooks));
    } catch (error) {
      emit(BooksLineState.error(message: error.toString()));
    }
  }
}
