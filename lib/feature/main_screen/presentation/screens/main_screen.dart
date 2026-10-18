import 'package:diplom_magister/feature/books_line/presentation/screens/books_line_screen.dart';
import 'package:diplom_magister/feature/home/presentation/screens/home_screen.dart';
import 'package:diplom_magister/feature/user_library/presentation/screens/user_library_screen.dart';
import 'package:flutter/material.dart';

class MainScreen extends StatefulWidget {
  const MainScreen({super.key});

  static Widget getScreen() => const MainScreen();

  @override
  State<MainScreen> createState() => _MainScreenState();
}

class _MainScreenState extends State<MainScreen> {
  late final List<BottomNavigationBarItem> items;
  late final List<Widget> widgets;
  int selectedIndex = 0;

  @override
  void initState() {
    super.initState();

    initItems();
    initWidgets();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: widgets[selectedIndex],
      bottomNavigationBar: BottomNavigationBar(
        selectedItemColor: Colors.brown,
        items: items,
        currentIndex: selectedIndex,
        onTap: (value) {
          setState(() {
            selectedIndex = value;
          });
        },
      ),
    );
  }

  void initItems() {
    items = [
      BottomNavigationBarItem(icon: Icon(Icons.home), label: 'Главная'),
      BottomNavigationBarItem(
        icon: Icon(Icons.line_weight_outlined),
        label: 'Книги',
      ),
      BottomNavigationBarItem(
        icon: Icon(Icons.library_books),
        label: 'Библиотека',
      ),
    ];
  }

  void initWidgets() {
    widgets = [
      HomeScreen.getScreen(),
      BooksLineScreen.getScreen(),
      UserLibraryScreen.getScreen(),
    ];
  }
}
