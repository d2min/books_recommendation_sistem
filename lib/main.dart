import 'package:diplom_magister/core/di/di_container.dart';
import 'package:diplom_magister/core/router_config/router_config.dart';
import 'package:diplom_magister/firebase_options.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  await Firebase.initializeApp(
    options: DefaultFirebaseOptions.currentPlatform,
  );

  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return Provider(
      create: (BuildContext context) => DiContainer(),
      child: MaterialApp.router(
        title: 'Books recomendation',
        routerConfig: routerConfig,
        theme: ThemeData.from(
          colorScheme: ColorScheme.fromSeed(seedColor: Colors.brown),
        ),
      ),
    );
  }
}
