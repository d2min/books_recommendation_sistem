import 'package:diplom_magister/feature/user_library/data/dto/user_library_book_dto.dart';
import 'package:diplom_magister/feature/user_library/domain/entities/book.dart';

abstract interface class UserLibraryRemoteDataSource {
  Future<List<UserLibraryBookDto>> getBooks();

  Future<void> updateBookStatus({
    required String bookId,
    required BookStatus status,
    double? rating,
  });

  Future<void> updateBookRating({
    required String bookId,
    required double rating,
  });
}

class UserLibraryRemoteDataSourceImpl implements UserLibraryRemoteDataSource {
  final List<UserLibraryBookDto> _books = [
    const UserLibraryBookDto(
      id: 'library-book-1',
      imageUrl: '',
      title: 'Мастер и Маргарита',
      genre: 'Роман',
      rating: 0,
      status: BookStatus.waiting,
    ),
    const UserLibraryBookDto(
      id: 'library-book-2',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/ru/1/10/Обложка_книги_%22Наваждения%22%2C_Макс_Фрай.jpg?utm_source=ru.wikipedia.org&utm_campaign=index&utm_content=original',
      title: 'Дюна',
      genre: 'Научная фантастика',
      rating: 0,
      status: BookStatus.waiting,
    ),
    const UserLibraryBookDto(
      id: 'library-book-3',
      imageUrl: 'https://i.pinimg.com/736x/29/e9/0f/29e90fbcac66748657516eb12f85832c.jpg',
      title: 'Преступление и наказание',
      genre: 'Классика',
      rating: 0,
      status: BookStatus.waiting,
    ),
  ];

  @override
  Future<List<UserLibraryBookDto>> getBooks() async =>
      List.unmodifiable(_books);

  @override
  Future<void> updateBookStatus({
    required String bookId,
    required BookStatus status,
    double? rating,
  }) async {
    final bookIndex = _books.indexWhere((book) => book.id == bookId);
    if (bookIndex == -1) {
      throw StateError('Книга с id $bookId не найдена');
    }

    // Изменяем только статус и рейтинг, остальные поля мок-записи сохраняются.
    _books[bookIndex] = _books[bookIndex].copyWith(
      status: status,
      rating: rating,
    );
  }

  @override
  Future<void> updateBookRating({
    required String bookId,
    required double rating,
  }) async {
    final bookIndex = _books.indexWhere((book) => book.id == bookId);
    if (bookIndex == -1) {
      throw StateError('Книга с id $bookId не найдена');
    }
    if (_books[bookIndex].status != BookStatus.completed) {
      throw StateError('Оценку можно изменить только у прочитанной книги');
    }

    _books[bookIndex] = _books[bookIndex].copyWith(rating: rating);
  }
}
