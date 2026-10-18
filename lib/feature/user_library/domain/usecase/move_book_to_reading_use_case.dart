import 'package:diplom_magister/feature/user_library/domain/entities/book.dart';
import 'package:diplom_magister/feature/user_library/domain/repository/user_library_repository.dart';

class MoveBookToReadingUseCase {
  final UserLibraryRepository repository;

  const MoveBookToReadingUseCase({required this.repository});

  Future<void> call({required String bookId}) {
    return repository.updateBookStatus(
      bookId: bookId,
      status: BookStatus.reading,
    );
  }
}
