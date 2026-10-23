import 'package:diplom_magister/core/di/di_register.dart';
import 'package:diplom_magister/feature/book_info/presentation/screens/book_info_screen.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

Widget bookInfoScreenTestApp() {
  return Provider.value(
    value: DiRegister.initRegister(),
    child: MaterialApp(
      home: BookInfoScreen.getScreen(),
      theme:
          ThemeData.from(
            colorScheme: ColorScheme.fromSeed(seedColor: Colors.brown),
          ).copyWith(
            cardTheme: CardThemeData(
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(20),
              ),
            ),
          ),
    ),
  );
}
