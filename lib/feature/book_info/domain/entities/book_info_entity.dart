class BookInfoEntity {
  final String title;
  final String category;
  final String author;
  final String publishDate;
  final String text;
  final double rating;
  final String? coverUrl;

  const BookInfoEntity({
    required this.title,
    required this.category,
    required this.author,
    required this.publishDate,
    required this.text,
    required this.rating,
    this.coverUrl,
  });
}
