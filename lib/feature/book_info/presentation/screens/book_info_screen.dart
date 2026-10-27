import 'package:diplom_magister/core/style/app_text_styles.dart';
import 'package:diplom_magister/core/di/di_provider.dart';
import 'package:diplom_magister/feature/book_info/domain/entities/book_info_entity.dart';
import 'package:diplom_magister/feature/book_info/domain/usecase/get_book_info_user_case.dart';
import 'package:diplom_magister/feature/book_info/presentation/bloc/book_info_bloc.dart';
import 'package:diplom_magister/feature/book_info/presentation/bloc/book_info_event.dart';
import 'package:diplom_magister/feature/book_info/presentation/bloc/book_info_state.dart';
import 'package:diplom_magister/feature/book_info/presentation/widgets/book_info_actions.dart';
import 'package:diplom_magister/feature/book_info/presentation/widgets/book_info_cover.dart';
import 'package:diplom_magister/feature/book_info/presentation/widgets/book_info_description.dart';
import 'package:diplom_magister/feature/book_info/presentation/widgets/book_info_heading.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

class BookInfoScreen extends StatelessWidget {
  const BookInfoScreen({super.key});

  static Widget getScreen() {
    return Builder(
      builder: (context) {
        return BlocProvider<BookInfoBloc>(
          create: (context) => BookInfoBloc(
            getBookInfoUserCase: context.inject<GetBookInfoUserCase>(),
          )..add(BookInfoEvent.load()),
          child: const BookInfoScreen(),
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return Scaffold(
      backgroundColor: theme.colorScheme.surface,
      appBar: AppBar(
        title: Text('Информаци о книге'),
        leading: IconButton(
          icon: Icon(Icons.arrow_back),
          onPressed: () {
            context.pop();
          },
        ),
      ),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: BlocBuilder<BookInfoBloc, BookInfoState>(
            builder: (context, state) => switch (state) {
              BookInfoStateLoading() => const Center(
                child: CircularProgressIndicator(),
              ),
              BookInfoStateLoaded(:final book) => _buildBookDetails(book),
              BookInfoStateError(:final message) => Center(
                child: Text(
                  message,
                  textAlign: TextAlign.center,
                  style: theme.textTheme.bodyLargeRegular,
                ),
              ),
            },
          ),
        ),
      ),
    );
  }

  Widget _buildBookDetails(BookInfoEntity book) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Expanded(
          child: SingleChildScrollView(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                BookInfoCover(book: book),
                const SizedBox(height: 16),
                BookInfoHeading(book: book),
                const SizedBox(height: 12),
                BookInfoDescription(book: book),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),
        BookInfoActions(
          onAddToLibrary: () {},
          onRate: () {},
        ),
      ],
    );
  }
}
