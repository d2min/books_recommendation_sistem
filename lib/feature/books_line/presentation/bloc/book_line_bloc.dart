import 'package:diplom_magister/feature/books_line/domain/usecase/get_books_line_usecase.dart';
import 'package:diplom_magister/feature/books_line/domain/usecase/get_more_books_line_usecase.dart';
import 'package:diplom_magister/feature/books_line/domain/usecase/post_status_books_line_usercase.dart';
import 'package:diplom_magister/feature/books_line/presentation/bloc/book_line_event.dart';
import 'package:diplom_magister/feature/books_line/presentation/bloc/book_line_state.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

class BooksLineBloc extends Bloc<BooksLineEvent, BooksLineState> {
  final GetBooksLineUsecase getBooksLineUsecase;
  final GetMoreBooksLineUsecase getMoreBooksLineUsecase;
  final PostStatusBooksLineUsecase postStatusBooksLineUsecase;

  BooksLineBloc({
    required this.getBooksLineUsecase,
    required this.getMoreBooksLineUsecase,
    required this.postStatusBooksLineUsecase,
  }) : super(BooksLineState.loading()) {
    on<BooksLineEventLoad>(onLoad);
    on<BooksLineEventLoadMore>(onLoadMore);
    on<BooksLineEventSetStatus>(onSetStatus);
  }

  Future<void> onLoad(
    BooksLineEventLoad event,
    Emitter emit,
  ) async {
    emit(BooksLineState.loading());
  }

  Future<void> onLoadMore(
    BooksLineEventLoadMore event,
    Emitter emit,
  ) async {
    emit(BooksLineState.loading());
  }

  Future<void> onSetStatus(
    BooksLineEventSetStatus event,
    Emitter emit,
  ) async {
    emit(BooksLineState.loading());
  }
}
