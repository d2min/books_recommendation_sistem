import 'package:diplom_magister/feature/book_info/data/dto/book_info_dto.dart';

abstract interface class BookInfoDatasource {
  Future<BookInfoDto> getBook();
  Future<void> setrate();
  Future<void> addToLibrary();
}

class BookInfoDatasourceImpl implements BookInfoDatasource {
  static const BookInfoDto _book = BookInfoDto(
    title: 'История громкой девочки',
    category: 'Хоррор',
    author: 'Роман Маркович',
    publishDate: '20.09.2026',
    text: 'Однажды днем мальчик по имени Р сидел и занимался своими делами, он практиковался для получения опыта для будущей работы но никак не мог понять что не так. После он услышал очень странный протяжный "Ууыыуеуыы-ПППуп" обернувшись он понял, что перед ним уже не его любимка Л а нечто другое, громкое, вонючее, смеющееся прямо тебе в лицо. Она не испытывала ни страха ни стыда ни раскаяния только хохот сопровождающийся мерзкими звуками "ППУП пу-ПУ"',
    rating: 2.4,
    coverUrl: 'https://upload.wikimedia.org/wikipedia/ru/1/10/Обложка_книги_%22Наваждения%22%2C_Макс_Фрай.jpg?utm_source=ru.wikipedia.org&utm_campaign=index&utm_content=original',
  );

  @override
  Future<void> addToLibrary() {
    throw UnimplementedError();
  }

  @override
  Future<BookInfoDto> getBook() async => _book;

  @override
  Future<void> setrate() {
    throw UnimplementedError();
  }
}
