import 'package:diplom_magister/feature/user_library/domain/entities/book.dart';

abstract interface class UserLibraryRepository {
  Future<List<Book>> getBooks();

  Future<void> updateBookStatus({
    required String bookId,
    required BookStatus status,
    double? rating,
  });

  Future<void> updateBookRating({
    required String bookId,
    required double rating,
  });
}
