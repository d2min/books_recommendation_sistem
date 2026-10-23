class BookLineEntity {
  final String id;
  final String title;
  final String author;
  final String category;
  final String? coverUrl;
  final int year;
  final double rating;

  const BookLineEntity({
    required this.id,
    required this.title,
    required this.author,
    required this.category,
    required this.year,
    required this.rating,
    this.coverUrl,
  });
}
