class BookLineEntity {
  final String id;
  final String title;
  final String author;
  final String category;
  final String? coverUrl;

  const BookLineEntity({
    required this.id,
    required this.title,
    required this.author,
    required this.category,
    this.coverUrl,
  });
}
