import 'package:diplom_magister/core/widgets/buttons/main_button.dart';
import 'package:diplom_magister/feature/onboarding/presentation/bloc/step_cubit/step_cubit.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

class OnboardingLibraryScreen extends StatefulWidget {
  const OnboardingLibraryScreen({super.key});

  static Widget getScreen() => const OnboardingLibraryScreen();

  @override
  State<OnboardingLibraryScreen> createState() =>
      _OnboardingLibraryScreenState();
}

class _OnboardingLibraryScreenState extends State<OnboardingLibraryScreen> {
  late TextEditingController _searchController;

  // todo заменить на БД
  final List<String> _availableBooks = const [
    'Война и мир',
    'Мастер и Маргарита',
    '1984',
    'Гарри Поттер и философский камень',
    'Гарри Поттер и кубок огня',
    'Гарри Поттер и дары смерти',
    'Преступление и наказание',
    'Лунное затмение',
    'Солнечные зайчики',
  ];

  final Set<String> _addedBooks = {};
  final List<String> _lastAddedBook = [];

  @override
  void initState() {
    super.initState();

    _searchController = TextEditingController();
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return Padding(
      padding: const EdgeInsets.all(16.0),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          IconButton(
            iconSize: 24,
            onPressed: () {
              BlocProvider.of<StepCubit>(context).toInit();
            },
            icon: const Icon(Icons.arrow_back_ios_new_rounded),
          ),
          SizedBox(height: 20),
          Row(
            children: [
              Icon(Icons.library_books, color: theme.colorScheme.primary),
              const SizedBox(width: 8),
              Text(
                'Добавлено книг: ${_addedBooks.length}',
                style: theme.textTheme.titleMedium?.copyWith(
                  fontWeight: FontWeight.w600,
                ),
              ),
            ],
          ),
          SizedBox(height: 24),
          Autocomplete<String>(
            optionsBuilder: (TextEditingValue value) {
              if (value.text.isEmpty) {
                return const Iterable<String>.empty();
              }
              final query = value.text.toLowerCase();

              return _availableBooks.where(
                (book) =>
                    book.toLowerCase().contains(query) &&
                    !_addedBooks.contains(book),
              );
            },
            onSelected: (String book) {
              setState(() {
                _addedBooks.add(book);

                if (_lastAddedBook.length > 5) {
                  _lastAddedBook.removeAt(0);
                }

                _lastAddedBook.add(book);
                _searchController.clear();
              });
            },
            fieldViewBuilder:
                (
                  context,
                  controller,
                  focusNode,
                  onFieldSubmitted,
                ) {
                  _searchController = controller;

                  return TextField(
                    controller: _searchController,
                    focusNode: focusNode,
                    decoration: const InputDecoration(
                      labelText: 'Название книги',
                      hintText: 'Начните вводить название...',
                      prefixIcon: Icon(Icons.search),
                      border: OutlineInputBorder(),
                    ),
                    onSubmitted: (_) {
                      _searchController.clear();
                    },
                  );
                },
          ),
          const SizedBox(height: 16),
          Text(
            'Последние 6 добавленные книги:',
            style: theme.textTheme.titleSmall?.copyWith(
              color: theme.colorScheme.onSurfaceVariant,
            ),
          ),
          const SizedBox(height: 8),
          if (_addedBooks.isEmpty)
            SizedBox(
              height: 200,
              child: Center(
                child: Padding(
                  padding: const EdgeInsets.symmetric(vertical: 24),
                  child: Text(
                    'Пока ничего не добавлено',
                    style: theme.textTheme.bodyMedium?.copyWith(
                      color: theme.colorScheme.onSurfaceVariant,
                    ),
                  ),
                ),
              ),
            )
          else
            ..._lastAddedBook.reversed.map((book) {
              return Card(
                margin: const EdgeInsets.symmetric(vertical: 4),
                child: ListTile(
                  leading: Icon(
                    Icons.book,
                    color: Theme.of(context).primaryColor,
                  ),
                  title: Text(book),
                ),
              );
            }),
          const Spacer(),
          Row(
            children: [
              MainButton(
                onPressed: () {
                  if (_addedBooks.length > 5) {
                    context.pushReplacement('/home');
                  } else {
                    BlocProvider.of<StepCubit>(context).toAddCategiry();
                  }
                },
                text: 'Продолжить',
                isActive: _addedBooks.isNotEmpty,
              ),
            ],
          ),
        ],
      ),
    );
  }
}
