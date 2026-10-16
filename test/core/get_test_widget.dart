import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

Widget getTestWidget({
  required Widget child,
  List<BlocProvider<dynamic>> blocs = const [],
  GoRouter? routerConfig,
  ThemeData? theme,
}) {
  if (routerConfig != null) {
    return MaterialApp.router(
      routerConfig: routerConfig,
      theme: theme,
      builder: (context, routedChild) {
        final Widget appChild = routedChild ?? child;
        if (blocs.isEmpty) {
          return appChild;
        }

        return MultiBlocProvider(providers: blocs, child: appChild);
      },
    );
  }

  final Widget appChild = blocs.isEmpty
      ? child
      : MultiBlocProvider(providers: blocs, child: child);

  return MaterialApp(theme: theme, home: appChild);
}
