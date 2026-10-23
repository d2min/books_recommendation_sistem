import 'package:diplom_magister/feature/home/data/dto/home_book_dto.dart';

abstract interface class HomeRemoteDataSource {
  Future<List<HomeBookDto>> fetchWeeklyBooks();
}

class HomeRemoteDataSourceImpl implements HomeRemoteDataSource {
  static const List<HomeBookDto> _books = [
    HomeBookDto(
      id: 'book-1',
      title: 'Краткая история почти всего на свете',
      author: 'Билл Брайсон',
      category: 'Научпоп',
      coverUrl: 'https://i.pinimg.com/736x/29/e9/0f/29e90fbcac66748657516eb12f85832c.jpg',
    ),
    HomeBookDto(
      id: 'book-2',
      title: 'Там, где раки поют',
      author: 'Делия Оуэнс',
      category: 'Роман',
      coverUrl: 'https://upload.wikimedia.org/wikipedia/ru/1/10/Обложка_книги_%22Наваждения%22%2C_Макс_Фрай.jpg?utm_source=ru.wikipedia.org&utm_campaign=index&utm_content=original',
    ),
    HomeBookDto(
      id: 'book-3',
      title: 'Завтра, и завтра, и завтра',
      author: 'Габриэль Зевин',
      category: 'Современная проза',
    ),
  ];

  @override
  Future<List<HomeBookDto>> fetchWeeklyBooks() async => _books;
}
