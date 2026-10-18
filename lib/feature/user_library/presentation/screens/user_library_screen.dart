import 'package:diplom_magister/core/di/di_provider.dart';
import 'package:diplom_magister/feature/user_library/domain/entities/book.dart';
import 'package:diplom_magister/feature/user_library/domain/usecase/complete_book_use_case.dart';
import 'package:diplom_magister/feature/user_library/domain/usecase/get_user_library_books_use_case.dart';
import 'package:diplom_magister/feature/user_library/domain/usecase/move_book_to_reading_use_case.dart';
import 'package:diplom_magister/feature/user_library/domain/usecase/update_book_rating_use_case.dart';
import 'package:diplom_magister/feature/user_library/presentation/bloc/user_library_bloc/user_library_bloc.dart';
import 'package:diplom_magister/feature/user_library/presentation/bloc/user_library_bloc/user_library_event.dart';
import 'package:diplom_magister/feature/user_library/presentation/bloc/user_library_bloc/user_library_state.dart';
import 'package:diplom_magister/feature/user_library/presentation/widgets/book_list_item.dart';
import 'package:diplom_magister/feature/user_library/presentation/widgets/complete_reading_bottom_sheet.dart';
import 'package:diplom_magister/feature/user_library/presentation/widgets/start_reading_bottom_sheet.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

class UserLibraryScreen extends StatefulWidget {
  const UserLibraryScreen({super.key});

  static Widget getScreen() {
    return Builder(
      builder: (context) {
        return BlocProvider<UserLibraryBloc>(
          create: (context) => UserLibraryBloc(
            getBooksUseCase: context.inject<GetUserLibraryBooksUseCase>(),
            moveBookToReadingUseCase: context
                .inject<MoveBookToReadingUseCase>(),
            completeBookUseCase: context.inject<CompleteBookUseCase>(),
            updateBookRatingUseCase: context.inject<UpdateBookRatingUseCase>(),
          )..add(UserLibraryEvent.load()),
          child: const UserLibraryScreen(),
        );
      },
    );
  }

  @override
  State<UserLibraryScreen> createState() => _UserLibraryScreenState();
}

class _UserLibraryScreenState extends State<UserLibraryScreen> {
  String? _highlightedBookId;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return DefaultTabController(
      length: BookStatus.values.length,
      child: Scaffold(
        backgroundColor: theme.colorScheme.surface,
        body: SafeArea(
          child: Column(
            children: [
              TabBar(
                labelColor: theme.colorScheme.primary,
                unselectedLabelColor: theme.colorScheme.onSurfaceVariant,
                indicatorColor: theme.colorScheme.primary,
                dividerColor: Colors.transparent,
                labelStyle: theme.textTheme.titleSmall?.copyWith(
                  fontWeight: FontWeight.w600,
                ),
                tabs: const [
                  Tab(text: 'Читаю'),
                  Tab(text: 'Хочу'),
                  Tab(text: 'Прочитано'),
                ],
              ),
              Expanded(
                child: BlocBuilder<UserLibraryBloc, UserLibraryState>(
                  builder: (context, state) => switch (state) {
                    UserLibraryLoadingState() => Center(
                      child: CircularProgressIndicator(
                        color: theme.colorScheme.primary,
                      ),
                    ),
                    UserLibraryLoadedState(:final books) => TabBarView(
                      children: BookStatus.values
                          .map(
                            (status) => _buildBookList(context, books, status),
                          )
                          .toList(),
                    ),
                    UserLibraryErrorState() => _buildErrorState(context),
                  },
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildBookList(
    BuildContext context,
    List<Book> books,
    BookStatus status,
  ) {
    final filteredBooks = books.where((book) => book.status == status).toList();

    if (filteredBooks.isEmpty) {
      return Center(child: Text(_emptyMessageFor(status)));
    }

    return ListView.builder(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
      itemCount: filteredBooks.length,
      itemBuilder: (context, index) {
        final book = filteredBooks[index];

        return BookListItem(
          book: book,
          isRatingVisible: status == BookStatus.completed,
          isHighlighted: book.id == _highlightedBookId,
          onPressStart: () => _highlightBook(book),
          onPressCancel: () => _clearBookHighlight(book),
          onLongPress: () => _showBookActions(context, book),
        );
      },
    );
  }

  Widget _buildErrorState(BuildContext context) {
    final theme = Theme.of(context);

    return Center(
      child: TextButton(
        onPressed: () {
          context.read<UserLibraryBloc>().add(UserLibraryEvent.load());
        },
        child: Text(
          'Не удалось загрузить библиотеку. Повторить?',
          style: theme.textTheme.bodyMedium?.copyWith(
            color: theme.colorScheme.onSurfaceVariant,
          ),
        ),
      ),
    );
  }

  String _emptyMessageFor(BookStatus status) => switch (status) {
    BookStatus.reading => 'Вы пока ничего не читаете',
    BookStatus.waiting => 'Список книг пуст',
    BookStatus.completed => 'Прочитанных книг пока нет',
  };

  void _highlightBook(Book book) {
    if (book.status == BookStatus.reading && _highlightedBookId != book.id) {
      setState(() => _highlightedBookId = book.id);
    }
  }

  void _clearBookHighlight(Book book) {
    if (_highlightedBookId == book.id) {
      setState(() => _highlightedBookId = null);
    }
  }

  Future<void> _showBookActions(BuildContext context, Book book) async {
    final bloc = context.read<UserLibraryBloc>();
    final theme = Theme.of(context);
    final isCompleted = book.status == BookStatus.completed;

    await showModalBottomSheet<void>(
      context: context,
      useSafeArea: true,
      backgroundColor: theme.colorScheme.surface,
      elevation: 0,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(16)),
      ),
      builder: (sheetContext) {
        if (book.status == BookStatus.waiting) {
          return StartReadingBottomSheet(
            onConfirm: () {
              bloc.add(UserLibraryEvent.moveToReading(bookId: book.id));
              Navigator.of(sheetContext).pop();
            },
          );
        }

        return CompleteReadingBottomSheet(
          initialRating: isCompleted ? book.rating : 0,
          confirmLabel: isCompleted ? 'Сохранить' : 'Прочитал',
          onCancel: () => Navigator.of(sheetContext).pop(),
          onComplete: (rating) {
            // Для прочитанной книги меняем только рейтинг, не повторяя смену статуса.
            final event = isCompleted
                ? UserLibraryEvent.updateRating(
                    bookId: book.id,
                    rating: rating,
                  )
                : UserLibraryEvent.completeBook(
                    bookId: book.id,
                    rating: rating,
                  );
            bloc.add(event);
            Navigator.of(sheetContext).pop();
          },
        );
      },
    );

    if (mounted) {
      _clearBookHighlight(book);
    }
  }
}
