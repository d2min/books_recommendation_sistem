import 'package:diplom_magister/feature/book_info/domain/entities/book_info_entity.dart';

abstract interface class BookInfoRepository {
  Future<BookInfoEntity> getBook();
  Future<void> addToLibrary();
  Future<void> setRate();
}
