import 'package:diplom_magister/core/di/di_container.dart';
import 'package:diplom_magister/core/di/di_register.dart';
import 'package:diplom_magister/core/router_config/router_config.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return Provider<DiContainer>(
      create: (BuildContext context) => DiRegister.initRegister(),
      child: MaterialApp.router(
        title: 'Книжный мир',
        routerConfig: routerConfig,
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
}
