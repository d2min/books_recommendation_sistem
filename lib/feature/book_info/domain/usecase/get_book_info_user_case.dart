import 'package:diplom_magister/feature/book_info/domain/entities/book_info_entity.dart';
import 'package:diplom_magister/feature/book_info/domain/repository/book_info_repository.dart';

class GetBookInfoUserCase {
  final BookInfoRepository bookInfoRepository;

  const GetBookInfoUserCase({required this.bookInfoRepository});

  Future<BookInfoEntity> call() async {
    return bookInfoRepository.getBook();
  }
}
