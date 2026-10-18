import 'package:diplom_magister/feature/home/domain/entities/book.dart';

class HomeBookDto {
  final String id;
  final String title;
  final String author;
  final String category;
  final String? coverUrl;

  const HomeBookDto({
    required this.id,
    required this.title,
    required this.author,
    required this.category,
    this.coverUrl,
  });

  Book toEntity() => Book(
    id: id,
    title: title,
    author: author,
    category: category,
    coverUrl: coverUrl,
  );
}
