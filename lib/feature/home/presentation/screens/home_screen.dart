import 'package:diplom_magister/core/di/di_provider.dart';
import 'package:diplom_magister/feature/home/domain/usecase/get_home_books_use_case.dart';
import 'package:diplom_magister/feature/home/presentation/bloc/home_bloc/home_bloc.dart';
import 'package:diplom_magister/feature/home/presentation/bloc/home_bloc/home_event.dart';
import 'package:diplom_magister/feature/home/presentation/bloc/home_bloc/home_state.dart';
import 'package:diplom_magister/feature/home/presentation/utils/home_greeting.dart';
import 'package:diplom_magister/feature/home/presentation/widgets/book_carousel.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  static Widget getScreen() {
    return Builder(
      builder: (context) {
        return BlocProvider<HomeBloc>(
          create: (context) => HomeBloc(
            getHomeBooksUseCase: context.inject<GetHomeBooksUseCase>(),
          )..add(HomeEvent.load()),
          child: const HomeScreen(),
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final greeting = homeGreetingFor(DateTime.now());

    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.fromLTRB(20, 24, 20, 20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                greeting,
                style: theme.textTheme.headlineSmall?.copyWith(
                  fontWeight: FontWeight.w800,
                ),
              ),
              const SizedBox(height: 10),
              Text(
                'Подходящие новинки недели',
                style: theme.textTheme.titleMedium?.copyWith(
                  color: theme.colorScheme.onSurfaceVariant,
                  fontWeight: FontWeight.w500,
                ),
              ),
              const SizedBox(height: 24),
              Expanded(
                child: BlocBuilder<HomeBloc, HomeState>(
                  builder: (context, state) => switch (state) {
                    HomeStateLoading() => const Center(
                      child: CircularProgressIndicator(),
                    ),
                    HomeStateLoaded(:final books) => BookCarousel(books: books),
                    HomeStateError() => const Center(
                      child: Text('Не удалось загрузить подборку книг'),
                    ),
                  },
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
