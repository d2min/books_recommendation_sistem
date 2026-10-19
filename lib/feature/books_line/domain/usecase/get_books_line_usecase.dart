import 'package:diplom_magister/feature/books_line/domain/entities/book_line_entity.dart';
import 'package:diplom_magister/feature/books_line/domain/repository/books_line_repository.dart';

class GetBooksLineUsecase {
  final BooksLineRepository booksLineRepository;

  const GetBooksLineUsecase({
    required this.booksLineRepository,
  });

  Future<List<BookLineEntity>> call() => booksLineRepository.load();
}
