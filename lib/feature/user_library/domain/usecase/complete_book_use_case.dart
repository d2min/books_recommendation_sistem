import 'package:diplom_magister/feature/user_library/domain/entities/book.dart';
import 'package:diplom_magister/feature/user_library/domain/repository/user_library_repository.dart';

class CompleteBookUseCase {
  final UserLibraryRepository repository;

  const CompleteBookUseCase({required this.repository});

  Future<void> call({required String bookId, required double rating}) {
    if (rating <= 0 || rating > 5) {
      throw ArgumentError.value(
        rating,
        'rating',
        'Оценка должна быть от 1 до 5',
      );
    }

    return repository.updateBookStatus(
      bookId: bookId,
      status: BookStatus.completed,
      rating: rating,
    );
  }
}
