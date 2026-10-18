import 'package:equatable/equatable.dart';

enum BookStatus { reading, waiting, completed }

class Book extends Equatable {
  final String id;
  final String imageUrl;
  final String title;
  final String genre;
  final double rating;
  final BookStatus status;

  const Book({
    required this.id,
    required this.imageUrl,
    required this.title,
    required this.genre,
    required this.rating,
    required this.status,
  });

  Book copyWith({
    String? imageUrl,
    String? title,
    String? genre,
    double? rating,
    BookStatus? status,
  }) {
    return Book(
      id: id,
      imageUrl: imageUrl ?? this.imageUrl,
      title: title ?? this.title,
      genre: genre ?? this.genre,
      rating: rating ?? this.rating,
      status: status ?? this.status,
    );
  }

  @override
  List<Object?> get props => [id, imageUrl, title, genre, rating, status];
}
