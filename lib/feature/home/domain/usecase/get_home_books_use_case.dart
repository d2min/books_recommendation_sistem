import 'package:diplom_magister/feature/home/domain/entities/book.dart';
import 'package:diplom_magister/feature/home/domain/repository/home_repository.dart';

class GetHomeBooksUseCase {
  final HomeRepository repository;

  const GetHomeBooksUseCase({required this.repository});

  Future<List<Book>> call() => repository.getWeeklyBooks();
}
