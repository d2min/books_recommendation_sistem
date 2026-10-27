import 'package:diplom_magister/core/router_config/routes.dart';
import 'package:diplom_magister/feature/book_info/presentation/screens/book_info_screen.dart';
import 'package:diplom_magister/feature/main_screen/presentation/screens/main_screen.dart';
import 'package:diplom_magister/feature/onboarding/presentation/screens/onboarding_screen.dart';
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

final GoRouter routerConfig = GoRouter(
  initialLocation: Routes.homeRoute.path,
  routes: <RouteBase>[
    GoRoute(
      path: Routes.homeRoute.path,
      builder: (BuildContext context, GoRouterState state) {
        return MainScreen.getScreen();
      },
      routes: [
        GoRoute(
          path: Routes.bookInfoRoute.path,
          builder: (BuildContext context, GoRouterState state) {
            return BookInfoScreen.getScreen();
          },
        ),
      ],
    ),
    GoRoute(
      path: Routes.onboardingRoute.path,
      builder: (BuildContext context, GoRouterState state) {
        return OnboardingScreen.getScreen();
      },
    ),
  ],
);
