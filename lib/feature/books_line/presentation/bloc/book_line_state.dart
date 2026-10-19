import 'package:equatable/equatable.dart';

sealed class BooksLineState extends Equatable {
  const BooksLineState();

  factory BooksLineState.loading() => BooksLineStateLoading();
  factory BooksLineState.loaded() => BooksLineStateLoaded();
  factory BooksLineState.error() => BooksLineStateError();
}

class BooksLineStateLoading extends BooksLineState {
  const BooksLineStateLoading();

  @override
  List<Object?> get props => [];
}

class BooksLineStateLoaded extends BooksLineState {
  const BooksLineStateLoaded();

  @override
  List<Object?> get props => [];
}

class BooksLineStateError extends BooksLineState {
  const BooksLineStateError();

  @override
  List<Object?> get props => [];
}
