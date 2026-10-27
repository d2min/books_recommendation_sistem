import 'package:diplom_magister/core/style/app_text_styles.dart';
import 'package:diplom_magister/core/di/di_provider.dart';
import 'package:diplom_magister/feature/books_line/domain/usecase/get_books_line_usecase.dart';
import 'package:diplom_magister/feature/books_line/domain/usecase/get_more_books_line_usecase.dart';
import 'package:diplom_magister/feature/books_line/domain/usecase/post_status_books_line_usercase.dart';
import 'package:diplom_magister/feature/books_line/presentation/bloc/book_line_bloc.dart';
import 'package:diplom_magister/feature/books_line/presentation/bloc/book_line_event.dart';
import 'package:diplom_magister/feature/books_line/presentation/bloc/book_line_state.dart';
import 'package:diplom_magister/feature/books_line/presentation/widgets/books_line_actions.dart';
import 'package:diplom_magister/feature/books_line/presentation/widgets/books_line_swipe_card.dart';
import 'package:diplom_magister/feature/books_line/presentation/widgets/empty_books_line_recommendations.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

class BooksLineScreen extends StatelessWidget {
  const BooksLineScreen({super.key});

  static Widget getScreen() {
    return Builder(
      builder: (context) {
        return BlocProvider<BooksLineBloc>(
          create: (context) => BooksLineBloc(
            getBooksLineUsecase: context.inject<GetBooksLineUsecase>(),
            getMoreBooksLineUsecase: context.inject<GetMoreBooksLineUsecase>(),
            postStatusBooksLineUsecase: context
                .inject<PostStatusBooksLineUsecase>(),
          )..add(BooksLineEvent.load()),
          child: const BooksLineScreen(),
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: BlocBuilder<BooksLineBloc, BooksLineState>(
            builder: (context, state) => switch (state) {
              BooksLineStateLoading() => const Center(
                child: CircularProgressIndicator(),
              ),
              BooksLineStateLoaded() =>
                state.currentBook == null
                    ? const EmptyBooksLineRecommendations()
                    : _buildRecommendations(context, state),
              BooksLineStateError(:final message) => Center(
                child: Text(
                  message,
                  textAlign: TextAlign.center,
                  style: Theme.of(context).textTheme.bodyLargeRegular,
                ),
              ),
            },
          ),
        ),
      ),
    );
  }

  Widget _buildRecommendations(
    BuildContext context,
    BooksLineStateLoaded state,
  ) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Expanded(
          child: BooksLineSwipeCard(
            book: state.currentBook!,
            isAnimating: state.isAnimating,
            swipeDirection: state.swipeDirection,
            onAnimationCompleted: () => context.read<BooksLineBloc>().add(
              BooksLineEvent.animationCompleted(),
            ),
          ),
        ),
        const SizedBox(height: 16),
        BooksLineActions(
          isAnimating: state.isAnimating,
          onWantToRead: () => context.read<BooksLineBloc>().add(
            BooksLineEvent.setStatus(isInterested: true),
          ),
          onNotInterested: () => context.read<BooksLineBloc>().add(
            BooksLineEvent.setStatus(isInterested: false),
          ),
        ),
      ],
    );
  }
}
