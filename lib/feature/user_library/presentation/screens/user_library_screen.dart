import 'package:flutter/material.dart';

class UserLibraryScreen extends StatelessWidget {
  const UserLibraryScreen({super.key});

  static Widget getScreen() => const UserLibraryScreen();

  @override
  Widget build(BuildContext context) {
    return Scaffold(body: Center(child: Text('Библиотека пользователя')));
  }
}
