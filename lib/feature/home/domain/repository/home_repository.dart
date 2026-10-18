import 'package:diplom_magister/feature/home/domain/entities/book.dart';

abstract interface class HomeRepository {
  Future<List<Book>> getWeeklyBooks();
}
