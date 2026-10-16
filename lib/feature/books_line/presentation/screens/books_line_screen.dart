import 'package:flutter/material.dart';

class BooksLineScreen extends StatelessWidget {
  const BooksLineScreen({super.key});

  static Widget getScreen() => const BooksLineScreen();

  @override
  Widget build(BuildContext context) {
    return Scaffold(body: Center(child: Text('Список рекомендаций')));
  }
}
