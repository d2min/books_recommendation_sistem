class Book {
  final String id;
  final String title;
  final String author;
  final String category;
  final String? coverUrl;

  const Book({
    required this.id,
    required this.title,
    required this.author,
    required this.category,
    this.coverUrl,
  });
}
