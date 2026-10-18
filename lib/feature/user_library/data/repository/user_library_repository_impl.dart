import 'package:diplom_magister/feature/user_library/data/datasource/user_library_remote_datasource.dart';
import 'package:diplom_magister/feature/user_library/domain/entities/book.dart';
import 'package:diplom_magister/feature/user_library/domain/repository/user_library_repository.dart';

class UserLibraryRepositoryImpl implements UserLibraryRepository {
  final UserLibraryRemoteDataSource remoteDataSource;

  const UserLibraryRepositoryImpl({required this.remoteDataSource});

  @override
  Future<List<Book>> getBooks() async {
    final books = await remoteDataSource.getBooks();

    return books.map((book) => book.toEntity()).toList(growable: false);
  }

  @override
  Future<void> updateBookStatus({
    required String bookId,
    required BookStatus status,
    double? rating,
  }) {
    return remoteDataSource.updateBookStatus(
      bookId: bookId,
      status: status,
      rating: rating,
    );
  }

  @override
  Future<void> updateBookRating({
    required String bookId,
    required double rating,
  }) {
    return remoteDataSource.updateBookRating(
      bookId: bookId,
      rating: rating,
    );
  }
}
