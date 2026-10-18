import 'package:equatable/equatable.dart';

sealed class UserLibraryEvent extends Equatable {
  const UserLibraryEvent();

  factory UserLibraryEvent.load() => UserLibraryEventLoad();
  factory UserLibraryEvent.moveToReading({required String bookId}) =>
      UserLibraryEventMoveToReading(
        bookId: bookId,
      );
  factory UserLibraryEvent.completeBook({
    required String bookId,
    required double rating,
  }) => UserLibraryCompleteBookEvent(
    bookId: bookId,
    rating: rating,
  );
  factory UserLibraryEvent.updateRating({
    required String bookId,
    required double rating,
  }) => UserLibraryEventUpdateRating(
    bookId: bookId,
    rating: rating,
  );
}

class UserLibraryEventLoad extends UserLibraryEvent {
  const UserLibraryEventLoad();

  @override
  List<Object?> get props => [];
}

class UserLibraryEventMoveToReading extends UserLibraryEvent {
  final String bookId;

  const UserLibraryEventMoveToReading({required this.bookId});

  @override
  List<Object?> get props => [bookId];
}

class UserLibraryCompleteBookEvent extends UserLibraryEvent {
  final String bookId;
  final double rating;

  const UserLibraryCompleteBookEvent({
    required this.bookId,
    required this.rating,
  });

  @override
  List<Object?> get props => [bookId, rating];
}

class UserLibraryEventUpdateRating extends UserLibraryEvent {
  final String bookId;
  final double rating;

  const UserLibraryEventUpdateRating({
    required this.bookId,
    required this.rating,
  });

  @override
  List<Object?> get props => [bookId, rating];
}
