import 'package:diplom_magister/feature/book_info/domain/entities/book_info_entity.dart';
import 'package:flutter/material.dart';

class BookInfoHeading extends StatelessWidget {
  final BookInfoEntity book;

  const BookInfoHeading({super.key, required this.book});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return Row(
      children: [
        Expanded(
          child: Text(
            book.title,
            key: const ValueKey('book-info-title'),
            maxLines: 2,
            overflow: TextOverflow.ellipsis,
            style: theme.textTheme.headlineSmall?.copyWith(
              fontWeight: FontWeight.w700,
              color: theme.colorScheme.onSurface,
            ),
          ),
        ),
        const SizedBox(width: 12),
        Chip(
          key: const ValueKey('book-info-category'),
          label: Text(
            book.category,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: theme.textTheme.labelLarge?.copyWith(
              color: theme.colorScheme.onSurfaceVariant,
              fontWeight: FontWeight.bold,
            ),
          ),
          backgroundColor: theme.colorScheme.surfaceContainerHighest,
          side: BorderSide.none,
          visualDensity: VisualDensity.compact,
        ),
      ],
    );
  }
}
