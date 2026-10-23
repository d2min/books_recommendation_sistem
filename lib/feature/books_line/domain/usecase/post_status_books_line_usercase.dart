import 'package:diplom_magister/feature/books_line/domain/repository/books_line_repository.dart';

class PostStatusBooksLineUsecase {
  final BooksLineRepository booksLineRepository;

  const PostStatusBooksLineUsecase({
    required this.booksLineRepository,
  });

  Future<void> call({required bool isInterested}) =>
      booksLineRepository.setStatus(isInterested: isInterested);
}
