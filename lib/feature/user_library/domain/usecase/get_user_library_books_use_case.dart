import 'package:diplom_magister/feature/user_library/domain/entities/book.dart';
import 'package:diplom_magister/feature/user_library/domain/repository/user_library_repository.dart';

class GetUserLibraryBooksUseCase {
  final UserLibraryRepository repository;

  const GetUserLibraryBooksUseCase({required this.repository});

  Future<List<Book>> call() => repository.getBooks();
}
