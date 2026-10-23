import 'package:diplom_magister/core/widgets/buttons/main_button.dart';
import 'package:diplom_magister/core/widgets/buttons/secondary_button.dart';
import 'package:flutter/material.dart';

class BooksLineActions extends StatelessWidget {
  final bool isAnimating;
  final VoidCallback onWantToRead;
  final VoidCallback onNotInterested;

  const BooksLineActions({
    super.key,
    required this.isAnimating,
    required this.onWantToRead,
    required this.onNotInterested,
  });

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        MainButton(
          key: const ValueKey('books-line-want-to-read'),
          text: 'Хочу прочитать',
          isEpended: false,
          isActive: !isAnimating,
          onPressed: onWantToRead,
        ),
        const SizedBox(height: 12),
        SecondaryButton(
          key: const ValueKey('books-line-not-interested'),
          text: 'Не интересно',
          isEpended: false,
          isActive: !isAnimating,
          onPressed: onNotInterested,
        ),
      ],
    );
  }
}
