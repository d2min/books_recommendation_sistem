import 'package:diplom_magister/feature/book_info/data/datasource/book_info_datasource.dart';
import 'package:diplom_magister/feature/book_info/domain/entities/book_info_entity.dart';
import 'package:diplom_magister/feature/book_info/domain/repository/book_info_repository.dart';

class BookInfoRepositoryImpl implements BookInfoRepository {
  final BookInfoDatasourceImpl bookInfoDatasourceImpl;

  BookInfoRepositoryImpl({required this.bookInfoDatasourceImpl});

  @override
  Future<void> addToLibrary() {
    throw UnimplementedError();
  }

  @override
  Future<BookInfoEntity> getBook() async {
    final book = await bookInfoDatasourceImpl.getBook();

    return book.toEntity();
  }

  @override
  Future<void> setRate() {
    throw UnimplementedError();
  }
}
