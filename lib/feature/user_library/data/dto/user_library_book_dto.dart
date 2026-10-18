import 'package:diplom_magister/feature/user_library/domain/entities/book.dart';

class UserLibraryBookDto {
  final String id;
  final String imageUrl;
  final String title;
  final String genre;
  final double rating;
  final BookStatus status;

  const UserLibraryBookDto({
    required this.id,
    required this.imageUrl,
    required this.title,
    required this.genre,
    required this.rating,
    required this.status,
  });

  UserLibraryBookDto copyWith({double? rating, BookStatus? status}) {
    return UserLibraryBookDto(
      id: id,
      imageUrl: imageUrl,
      title: title,
      genre: genre,
      rating: rating ?? this.rating,
      status: status ?? this.status,
    );
  }

  Book toEntity() => Book(
    id: id,
    imageUrl: imageUrl,
    title: title,
    genre: genre,
    rating: rating,
    status: status,
  );
}
