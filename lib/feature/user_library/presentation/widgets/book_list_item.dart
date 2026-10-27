import 'package:diplom_magister/core/router_config/routes.dart';
import 'package:diplom_magister/core/style/app_text_styles.dart';
import 'package:diplom_magister/feature/user_library/domain/entities/book.dart';
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

class BookListItem extends StatelessWidget {
  final Book book;
  final bool isRatingVisible;
  final bool isHighlighted;
  final VoidCallback onPressStart;
  final VoidCallback onPressCancel;
  final VoidCallback onLongPress;

  const BookListItem({
    super.key,
    required this.book,
    required this.isRatingVisible,
    required this.isHighlighted,
    required this.onPressStart,
    required this.onPressCancel,
    required this.onLongPress,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return LayoutBuilder(
      builder: (context, constraints) {
        final coverWidth = constraints.maxWidth * 0.3;

        return GestureDetector(
          behavior: HitTestBehavior.opaque,
          onLongPressDown: (_) => onPressStart(),
          onLongPressCancel: onPressCancel,
          onLongPress: onLongPress,
          onTapUp: (_) => onPressCancel(),
          onTap: () {
            context.go(
              Routes.bookInfoRoute.location(pathParameters: {'id': '1'}),
            );
          },
          child: AnimatedContainer(
            duration: const Duration(milliseconds: 320),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(14),
              color: isHighlighted
                  ? Theme.of(context).colorScheme.secondary.withAlpha(100)
                  : Colors.transparent,
            ),
            padding: const EdgeInsets.symmetric(vertical: 10),
            child: Padding(
              padding: const EdgeInsets.all(8.0),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.center,
                children: [
                  SizedBox(
                    width: coverWidth,
                    height: 132,
                    child: _BookCover(imageUrl: book.imageUrl),
                  ),
                  const SizedBox(width: 14),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Text(
                          book.title,
                          maxLines: 2,
                          overflow: TextOverflow.ellipsis,
                          style: theme.textTheme.titleMediumSemiBold,
                        ),
                        const SizedBox(height: 6),
                        Text(
                          book.genre,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: theme.textTheme.bodyMediumRegular.copyWith(
                            color: theme.colorScheme.onSurfaceVariant,
                          ),
                        ),
                        if (isRatingVisible) ...[
                          const SizedBox(height: 8),
                          Align(
                            alignment: Alignment.centerRight,
                            child: _BookRating(rating: book.rating),
                          ),
                        ],
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ),
        );
      },
    );
  }
}

class _BookCover extends StatelessWidget {
  final String imageUrl;

  const _BookCover({required this.imageUrl});

  @override
  Widget build(BuildContext context) {
    final primary = Theme.of(context).colorScheme.primary;
    final secondary = Theme.of(context).colorScheme.onPrimary;

    if (imageUrl.isEmpty) {
      return DecoratedBox(
        decoration: BoxDecoration(
          color: primary,
          borderRadius: BorderRadius.circular(12),
        ),
        child: Center(
          child: Icon(
            Icons.menu_book,
            color: secondary,
          ),
        ),
      );
    }

    return DecoratedBox(
      decoration: BoxDecoration(
        color: primary,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Image.network(
        imageUrl,
        fit: BoxFit.cover,
        errorBuilder: (context, error, stackTrace) =>
            ColoredBox(color: primary),
      ),
    );
  }
}

class _BookRating extends StatelessWidget {
  final double rating;

  const _BookRating({required this.rating});

  @override
  Widget build(BuildContext context) {
    final primary = Theme.of(context).colorScheme.primary;

    return Row(
      mainAxisSize: MainAxisSize.min,
      children: List.generate(
        5,
        (index) => Icon(
          index + 1 <= rating ? Icons.star : Icons.star_border,
          size: 18,
          color: primary,
        ),
      ),
    );
  }
}
