import 'package:diplom_magister/feature/home/domain/entities/book.dart';
import 'package:equatable/equatable.dart';

sealed class HomeState extends Equatable {
  const HomeState();

  factory HomeState.loading() => HomeStateLoading();
  factory HomeState.loaded({required List<Book> books}) =>
      HomeStateLoaded(books: books);
  factory HomeState.error({required String message}) =>
      HomeStateError(message: message);
}

class HomeStateLoading extends HomeState {
  const HomeStateLoading();

  @override
  List<Object?> get props => [];
}

class HomeStateLoaded extends HomeState {
  final List<Book> books;

  const HomeStateLoaded({required this.books});

  @override
  List<Object?> get props => [books];
}

class HomeStateError extends HomeState {
  final String message;

  const HomeStateError({required this.message});

  @override
  List<Object?> get props => [message];
}
