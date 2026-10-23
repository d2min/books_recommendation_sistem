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
    ),
    BookLineDto(
      id: 'line-book-2',
      title: 'Цветы для Элджернона',
      author: 'Дэниел Киз',
      category: 'Научная фантастика',
      year: 1966,
      rating: 4.8,
      coverUrl: 'https://www.google.com/url?sa=t&source=web&rct=j&url=https%3A%2F%2Fwww.pinterest.com%2Fenotur%2F%25D0%25BE%25D0%25B1%25D0%25BB%25D0%25BE%25D0%25B6%25D0%25BA%25D0%25B8-%25D0%25BA%25D0%25BD%25D0%25B8%25D0%25B3%2F&ved=0CBcQjRxqFwoTCKDj0_P8z5cDFQAAAAAdAAAAABA4&opi=89978449',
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
