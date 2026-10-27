import 'package:diplom_magister/core/router_config/routes.dart';
import 'package:diplom_magister/core/style/app_text_styles.dart';
import 'package:diplom_magister/feature/books_line/domain/entities/book_line_entity.dart';
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

class BooksLineBookCard extends StatelessWidget {
  final BookLineEntity book;

  const BooksLineBookCard({super.key, required this.book});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return InkWell(
      onTap: () {
        context.go(Routes.bookInfoRoute.location(pathParameters: {'id': '1'}));
      },
      child: Card(
        key: const ValueKey('books-line-book-card'),
        margin: EdgeInsets.zero,
        clipBehavior: Clip.antiAlias,
        shape: theme.cardTheme.shape,
        child: Stack(
          fit: StackFit.expand,
          children: [
            _BookBackground(book: book),
            DecoratedBox(
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: [
                    theme.colorScheme.scrim.withValues(alpha: 0.55),
                    theme.colorScheme.scrim.withValues(alpha: 0.04),
                    theme.colorScheme.scrim.withValues(alpha: 0.52),
                  ],
                ),
              ),
            ),
            Padding(
              padding: const EdgeInsets.all(24),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    book.title,
                    key: const ValueKey('books-line-book-title'),
                    maxLines: 3,
                    overflow: TextOverflow.ellipsis,
                    style: theme.textTheme.headlineMediumBold.copyWith(
                      color: theme.colorScheme.onPrimary,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    book.author,
                    key: const ValueKey('books-line-book-author'),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: theme.textTheme.titleMediumRegular.copyWith(
                      color: theme.colorScheme.onPrimary,
                    ),
                  ),
                  const Spacer(),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    crossAxisAlignment: CrossAxisAlignment.end,
                    children: [
                      Text(
                        '${book.year}',
                        key: const ValueKey('books-line-book-year'),
                        style: theme.textTheme.titleMediumSemiBold.copyWith(
                          color: theme.colorScheme.onPrimary,
                        ),
                      ),
                      Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Icon(
                            Icons.star_rounded,
                            color: theme.colorScheme.tertiaryContainer,
                          ),
                          const SizedBox(width: 4),
                          Text(
                            book.rating.toStringAsFixed(1),
                            key: const ValueKey('books-line-book-rating'),
                            style: theme.textTheme.titleMediumSemiBold.copyWith(
                              color: theme.colorScheme.onPrimary,
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _BookBackground extends StatelessWidget {
  final BookLineEntity book;

  const _BookBackground({required this.book});

  @override
  Widget build(BuildContext context) {
    final Color backgroundColor = Theme.of(context).colorScheme.primary;
    final String? coverUrl = book.coverUrl;

    if (coverUrl == null || coverUrl.isEmpty) {
      return ColoredBox(color: backgroundColor);
    }

    return Image.network(
      coverUrl,
      fit: BoxFit.cover,
      errorBuilder: (context, error, stackTrace) =>
          ColoredBox(color: backgroundColor),
    );
  }
}
