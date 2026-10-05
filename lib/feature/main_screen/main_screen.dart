import 'package:diplom_magister/feature/books_line/book_line.dart';
import 'package:diplom_magister/feature/home/home_screen.dart';
import 'package:diplom_magister/feature/user_library/user_library.dart';
import 'package:flutter/material.dart';

class MainScreen extends StatefulWidget {
  const new({super.key});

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
        selectedItemColor: Colors.green,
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
    widgets = [HomeScreen(), UserLibrary(), BookLine()];
  }
}
