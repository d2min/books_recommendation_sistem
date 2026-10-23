import 'package:diplom_magister/feature/books_line/data/dto/book_line_dto.dart';

abstract interface class BooksLineRemoteDatasource {
  Future<List<BookLineDto>> load();
  Future<List<BookLineDto>> loadMore();
  Future<void> setStatus({required bool isInterested});
}

class BooksLineRemoteDatasourceImpl implements BooksLineRemoteDatasource {
  static const List<BookLineDto> _books = [
    BookLineDto(
      id: 'line-book-1',
      title: 'Маленькая жизнь',
      author: 'Ханья Янагихара',
      category: 'Современная проза',
      year: 2015,
      rating: 4.6,
      coverUrl: 'https://upload.wikimedia.org/wikipedia/ru/1/10/Обложка_книги_%22Наваждения%22%2C_Макс_Фрай.jpg?utm_source=ru.wikipedia.org&utm_campaign=index&utm_content=original',
    ),
    BookLineDto(
      id: 'line-book-2',
      title: 'Цветы для Элджернона',
      author: 'Дэниел Киз',
      category: 'Научная фантастика',
      year: 1966,
      rating: 4.8,
      coverUrl: 'https://i.pinimg.com/736x/29/e9/0f/29e90fbcac66748657516eb12f85832c.jpg',
    ),
    BookLineDto(
      id: 'line-book-3',
      title: 'Нормальные люди',
      author: 'Салли Руни',
      category: 'Роман',
      year: 2018,
      rating: 4.2,
    ),
  ];

  @override
  Future<List<BookLineDto>> load() async => _books;

  @override
  Future<List<BookLineDto>> loadMore() async => const [];

  @override
  Future<void> setStatus({required bool isInterested}) async {}
}
