import 'package:diplom_magister/feature/book_info/domain/entities/book_info_entity.dart';

class BookInfoDto {
  final String title;
  final String category;
  final String author;
  final String publishDate;
  final String text;
  final double rating;
  final String? coverUrl;

  const BookInfoDto({
    required this.title,
    required this.category,
    required this.author,
    required this.publishDate,
    required this.text,
    required this.rating,
    this.coverUrl,
  });

  BookInfoEntity toEntity() {
    return BookInfoEntity(
      title: title,
      category: category,
      author: author,
      publishDate: publishDate,
      text: text,
      rating: rating,
      coverUrl: coverUrl,
    );
  }
}
