import 'package:diplom_magister/feature/books_line/domain/entities/book_line_entity.dart';
import 'package:diplom_magister/feature/books_line/domain/repository/books_line_repository.dart';

class GetMoreBooksLineUsecase {
  final BooksLineRepository booksLineRepository;

  const GetMoreBooksLineUsecase({
    required this.booksLineRepository,
  });

  Future<List<BookLineEntity>> call() => booksLineRepository.loadMore();
}
