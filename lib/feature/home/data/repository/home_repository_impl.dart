import 'package:diplom_magister/feature/home/data/datasource/home_remote_datasource.dart';
import 'package:diplom_magister/feature/home/domain/entities/book.dart';
import 'package:diplom_magister/feature/home/domain/repository/home_repository.dart';

class HomeRepositoryImpl implements HomeRepository {
  final HomeRemoteDataSource remoteDataSource;

  const HomeRepositoryImpl({required this.remoteDataSource});

  @override
  Future<List<Book>> getWeeklyBooks() async {
    final books = await remoteDataSource.fetchWeeklyBooks();

    return books.map((book) => book.toEntity()).toList(growable: false);
  }
}
