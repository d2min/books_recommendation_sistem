import 'package:diplom_magister/feature/book_info/domain/repository/book_info_repository.dart';

class AddToLibraryBookInfoUserCase {
  final BookInfoRepository bookInfoRepository;

  const AddToLibraryBookInfoUserCase({required this.bookInfoRepository});

  Future<void> call(int bookId) async {
    bookInfoRepository.addToLibrary();
  }
}
