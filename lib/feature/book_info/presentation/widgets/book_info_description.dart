import 'package:diplom_magister/core/style/app_text_styles.dart';
import 'package:diplom_magister/feature/book_info/domain/entities/book_info_entity.dart';
import 'package:flutter/material.dart';

class BookInfoDescription extends StatelessWidget {
  final BookInfoEntity book;

  const BookInfoDescription({super.key, required this.book});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return Text(
      book.text,
      key: const ValueKey('book-info-description'),
      maxLines: 10,
      overflow: TextOverflow.ellipsis,
      style: theme.textTheme.bodyLargeRegular.copyWith(
        color: theme.colorScheme.onSurface,
      ),
    );
  }
}
