import 'package:diplom_magister/feature/books_line/domain/entities/book_line_entity.dart';

abstract interface class BooksLineRepository {
  Future<List<BookLineEntity>> load();
  Future<List<BookLineEntity>> loadMore();
  Future<void> setStatus({required bool isInterested});
}
