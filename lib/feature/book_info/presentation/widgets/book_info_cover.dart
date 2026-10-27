import 'package:diplom_magister/core/style/app_text_styles.dart';
import 'package:diplom_magister/feature/book_info/domain/entities/book_info_entity.dart';
import 'package:flutter/material.dart';

class BookInfoCover extends StatelessWidget {
  final BookInfoEntity book;

  const BookInfoCover({
    super.key,
    required this.book,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return Card(
      key: const ValueKey('book-info-cover'),
      margin: EdgeInsets.zero,
      clipBehavior: Clip.antiAlias,
      shape: theme.cardTheme.shape,
      child: AspectRatio(
        aspectRatio: 3 / 4,
        child: Stack(
          fit: StackFit.expand,
          children: [
            _buildCoverImage(theme),
            Align(
              alignment: Alignment.bottomCenter,
              child: ColoredBox(
                color: theme.colorScheme.scrim.withValues(alpha: 0.45),
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    crossAxisAlignment: CrossAxisAlignment.end,
                    children: [
                      _CoverMetadata(
                        label: 'Дата публикации',
                        value: book.publishDate,
                        textAlignment: TextAlign.start,
                      ),
                      _CoverMetadata(
                        label: 'Рейтинг',
                        value: book.rating.toStringAsFixed(1),
                        textAlignment: TextAlign.end,
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildCoverImage(ThemeData theme) {
    final String? coverUrl = book.coverUrl;
    final Color fallbackColor = theme.colorScheme.surfaceContainerHighest;

    if (coverUrl == null || coverUrl.isEmpty) {
      return ColoredBox(
        key: const ValueKey('book-info-cover-fallback'),
        color: fallbackColor,
      );
    }

    return Image.network(
      coverUrl,
      key: const ValueKey('book-info-cover-image'),
      fit: BoxFit.cover,
      errorBuilder: (context, error, stackTrace) =>
          ColoredBox(color: fallbackColor),
    );
  }
}

class _CoverMetadata extends StatelessWidget {
  final String label;
  final String value;
  final TextAlign textAlignment;

  const _CoverMetadata({
    required this.label,
    required this.value,
    required this.textAlignment,
  });

  @override
  Widget build(BuildContext context) {
    final textTheme = Theme.of(context).textTheme;
    final Color textColor = Theme.of(context).colorScheme.onInverseSurface;

    return Column(
      crossAxisAlignment: textAlignment == TextAlign.start
          ? CrossAxisAlignment.start
          : CrossAxisAlignment.end,
      mainAxisSize: MainAxisSize.min,
      children: [
        Text(
          label,
          textAlign: textAlignment,
          style: textTheme.labelMediumMedium.copyWith(color: textColor),
        ),
        Text(
          value,
          textAlign: textAlignment,
          style: textTheme.titleMediumSemiBold.copyWith(
            color: textColor,
          ),
        ),
      ],
    );
  }
}
