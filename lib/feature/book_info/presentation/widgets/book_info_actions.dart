import 'package:diplom_magister/core/widgets/buttons/main_button.dart';
import 'package:flutter/material.dart';

class BookInfoActions extends StatelessWidget {
  final VoidCallback onAddToLibrary;
  final VoidCallback onRate;

  const BookInfoActions({
    super.key,
    required this.onAddToLibrary,
    required this.onRate,
  });

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Expanded(
          flex: 4,
          child: MainButton(
            key: const ValueKey('book-info-add-button'),
            onPressed: onAddToLibrary,
            isEpended: false,
            text: 'Добавить в библиотеку',
          ),
        ),
        const SizedBox(width: 12),
        Expanded(
          flex: 1,
          child: MainButton(
            key: const ValueKey('book-info-rate-button'),
            onPressed: onRate,
            isEpended: false,
            child: Icon(
              Icons.star_rounded,
              semanticLabel: 'Оценить книгу',
            ),
          ),
        ),
      ],
    );
  }
}
