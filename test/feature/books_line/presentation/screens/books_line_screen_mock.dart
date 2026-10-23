import 'package:diplom_magister/core/di/di_container.dart';
import 'package:diplom_magister/feature/books_line/domain/entities/book_line_entity.dart';
import 'package:diplom_magister/feature/books_line/domain/repository/books_line_repository.dart';
import 'package:diplom_magister/feature/books_line/domain/usecase/get_books_line_usecase.dart';
import 'package:diplom_magister/feature/books_line/domain/usecase/get_more_books_line_usecase.dart';
import 'package:diplom_magister/feature/books_line/domain/usecase/post_status_books_line_usercase.dart';
import 'package:diplom_magister/feature/books_line/presentation/screens/books_line_screen.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

class FakeBooksLineRepository implements BooksLineRepository {
  final List<BookLineEntity> books;
  final List<bool> receivedStatuses = [];

  FakeBooksLineRepository({List<BookLineEntity>? books})
    : books = books ?? sampleBooksLine;

  @override
  Future<List<BookLineEntity>> load() async => books;

  @override
  Future<List<BookLineEntity>> loadMore() async => const [];

  @override
  Future<void> setStatus({required bool isInterested}) async {
    receivedStatuses.add(isInterested);
  }
}

const List<BookLineEntity> sampleBooksLine = [
  BookLineEntity(
    id: 'test-book-1',
    title: 'Первая книга',
    author: 'Автор первой книги',
    category: 'Роман',
    year: 2020,
    rating: 4.7,
  ),
  BookLineEntity(
    id: 'test-book-2',
    title: 'Вторая книга',
    author: 'Автор второй книги',
    category: 'Фантастика',
    year: 2022,
    rating: 4.3,
  ),
];

Widget booksLineTestApp({required FakeBooksLineRepository repository}) {
  final DiContainer container = DiContainer()
    ..register<GetBooksLineUsecase>(
      GetBooksLineUsecase(booksLineRepository: repository),
    )
    ..register<GetMoreBooksLineUsecase>(
      GetMoreBooksLineUsecase(booksLineRepository: repository),
    )
    ..register<PostStatusBooksLineUsecase>(
      PostStatusBooksLineUsecase(booksLineRepository: repository),
    );

  return Provider<DiContainer>.value(
    value: container,
    child: MaterialApp(
      home: BooksLineScreen.getScreen(),
      theme:
          ThemeData.from(
            colorScheme: ColorScheme.fromSeed(seedColor: Colors.brown),
          ).copyWith(
            cardTheme: CardThemeData(
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(20),
              ),
            ),
          ),
    ),
  );
}
