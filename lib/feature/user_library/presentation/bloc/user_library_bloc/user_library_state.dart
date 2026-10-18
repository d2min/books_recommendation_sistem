import 'package:diplom_magister/feature/user_library/domain/entities/book.dart';
import 'package:equatable/equatable.dart';

sealed class UserLibraryState extends Equatable {
  const UserLibraryState();

  const factory UserLibraryState.loading() = UserLibraryLoadingState;
  factory UserLibraryState.loaded({required List<Book> books}) =>
      UserLibraryLoadedState(
        books: books,
      );
  factory UserLibraryState.error({required String message}) =>
      UserLibraryErrorState(
        message: message,
      );
}

class UserLibraryLoadingState extends UserLibraryState {
  const UserLibraryLoadingState();

  @override
  List<Object?> get props => [];
}

class UserLibraryLoadedState extends UserLibraryState {
  final List<Book> books;

  const UserLibraryLoadedState({required this.books});

  @override
  List<Object?> get props => [books];
}

class UserLibraryErrorState extends UserLibraryState {
  final String message;

  const UserLibraryErrorState({required this.message});

  @override
  List<Object?> get props => [message];
}
