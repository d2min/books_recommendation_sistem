import 'package:diplom_magister/core/style/app_text_styles.dart';
import 'package:flutter/material.dart';

class EmptyBooksLineRecommendations extends StatelessWidget {
  const EmptyBooksLineRecommendations({super.key});

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Text(
        'Пока рекомендаций нет, попробуйте добавить новые книги в библиотеку',
        textAlign: TextAlign.center,
        style: Theme.of(context).textTheme.titleMediumRegular,
      ),
    );
  }
}
