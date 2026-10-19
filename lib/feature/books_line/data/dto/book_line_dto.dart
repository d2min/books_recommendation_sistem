import 'package:diplom_magister/feature/books_line/domain/entities/book_line_entity.dart';

class BookLineDto {
  final String id;
  final String title;
  final String author;
  final String category;
  final String? coverUrl;

  const BookLineDto({
    required this.id,
    required this.title,
    required this.author,
    required this.category,
    this.coverUrl,
  });

  BookLineEntity toEntity() => BookLineEntity(
    id: id,
    title: title,
    author: author,
    category: category,
    coverUrl: coverUrl,
  );
}
