import 'package:diplom_magister/feature/books_line/data/dto/book_line_dto.dart';

abstract interface class BooksLineRemoteDatasource {
  Future<List<BookLineDto>> load();
  Future<List<BookLineDto>> loadMore();
  Future<void> setStatus();
}

class BooksLineRemoteDatasourceImpl implements BooksLineRemoteDatasource {
  @override
  Future<List<BookLineDto>> load() async {
    return [];
  }

  @override
  Future<List<BookLineDto>> loadMore() async {
    return [];
  }

  @override
  Future<void> setStatus() async {
    // todo сделать изменение статуса
    throw UnimplementedError();
  }
}
