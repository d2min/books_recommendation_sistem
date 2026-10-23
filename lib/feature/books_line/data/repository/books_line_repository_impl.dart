import 'package:diplom_magister/feature/books_line/data/datasource/books_line_remote_datasource.dart';
import 'package:diplom_magister/feature/books_line/data/dto/book_line_dto.dart';
import 'package:diplom_magister/feature/books_line/domain/entities/book_line_entity.dart';
import 'package:diplom_magister/feature/books_line/domain/repository/books_line_repository.dart';

class BooksLineRepositoryImpl implements BooksLineRepository {
  final BooksLineRemoteDatasourceImpl booksLineRemoteDatasource;

  const BooksLineRepositoryImpl({
    required this.booksLineRemoteDatasource,
  });

  @override
  Future<List<BookLineEntity>> load() async {
    final List<BookLineDto> bookLineDto = await booksLineRemoteDatasource
        .load();

    return bookLineDto.map((book) => book.toEntity()).toList();
  }

  @override
  Future<List<BookLineEntity>> loadMore() async {
    final List<BookLineDto> bookLineDto = await booksLineRemoteDatasource
        .loadMore();

    return bookLineDto.map((book) => book.toEntity()).toList();
  }

  @override
  Future<void> setStatus({required bool isInterested}) async {
    await booksLineRemoteDatasource.setStatus(isInterested: isInterested);
  }
}
