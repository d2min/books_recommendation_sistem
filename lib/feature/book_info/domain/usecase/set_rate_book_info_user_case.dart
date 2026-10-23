import 'package:diplom_magister/feature/book_info/domain/repository/book_info_repository.dart';

class SetRateBookInfoUserCase {
  final BookInfoRepository bookInfoRepository;

  const SetRateBookInfoUserCase({required this.bookInfoRepository});

  Future<void> call(int bookId) async {
    return bookInfoRepository.setRate();
  }
}
