import 'package:diplom_magister/feature/books_line/domain/entities/book_line_entity.dart';
import 'package:equatable/equatable.dart';

enum BooksLineSwipeDirection { right, left }

sealed class BooksLineState extends Equatable {
  const BooksLineState();

  factory BooksLineState.loading() => const BooksLineStateLoading();
  factory BooksLineState.loaded({
    required List<BookLineEntity> books,
    int currentIndex = 0,
    bool isAnimating = false,
    BooksLineSwipeDirection? swipeDirection,
  }) => BooksLineStateLoaded(
    books: books,
    currentIndex: currentIndex,
    isAnimating: isAnimating,
    swipeDirection: swipeDirection,
  );
  factory BooksLineState.error({required String message}) =>
      BooksLineStateError(message: message);
}

class BooksLineStateLoading extends BooksLineState {
  const BooksLineStateLoading();

  @override
  List<Object?> get props => [];
}

class BooksLineStateLoaded extends BooksLineState {
  final List<BookLineEntity> books;
  final int currentIndex;
  final bool isAnimating;
  final BooksLineSwipeDirection? swipeDirection;

  const BooksLineStateLoaded({
    required this.books,
    this.currentIndex = 0,
    this.isAnimating = false,
    this.swipeDirection,
  });

  BookLineEntity? get currentBook =>
      currentIndex < books.length ? books[currentIndex] : null;

  BooksLineStateLoaded copyWith({
    List<BookLineEntity>? books,
    int? currentIndex,
    bool? isAnimating,
    BooksLineSwipeDirection? swipeDirection,
    bool clearSwipeDirection = false,
  }) {
    return BooksLineStateLoaded(
      books: books ?? this.books,
      currentIndex: currentIndex ?? this.currentIndex,
      isAnimating: isAnimating ?? this.isAnimating,
      swipeDirection: clearSwipeDirection
          ? null
          : swipeDirection ?? this.swipeDirection,
    );
  }

  @override
  List<Object?> get props => [books, currentIndex, isAnimating, swipeDirection];
}

class BooksLineStateError extends BooksLineState {
  final String message;

  const BooksLineStateError({required this.message});

  @override
  List<Object?> get props => [message];
}
