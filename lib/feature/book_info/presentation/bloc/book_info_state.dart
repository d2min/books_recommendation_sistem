import 'package:diplom_magister/feature/book_info/domain/entities/book_info_entity.dart';
import 'package:equatable/equatable.dart';

sealed class BookInfoState extends Equatable {
  const BookInfoState();

  factory BookInfoState.loading() => const BookInfoStateLoading();
  factory BookInfoState.loaded({required BookInfoEntity book}) =>
      BookInfoStateLoaded(book: book);
  factory BookInfoState.error({required String message}) =>
      BookInfoStateError(message: message);
}

class BookInfoStateLoading extends BookInfoState {
  const BookInfoStateLoading();

  @override
  List<Object?> get props => [];
}

class BookInfoStateLoaded extends BookInfoState {
  final BookInfoEntity book;

  const BookInfoStateLoaded({required this.book});

  @override
  List<Object?> get props => [book];
}

class BookInfoStateError extends BookInfoState {
  final String message;

  const BookInfoStateError({required this.message});

  @override
  List<Object?> get props => [message];
}
