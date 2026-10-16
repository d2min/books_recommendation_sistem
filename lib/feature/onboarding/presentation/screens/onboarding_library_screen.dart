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
  TextEditingController? _searchController;
  final Set<String> _addedBooks = {};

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

  @override
  void initState() {
    super.initState();
    // Загружаем выбранные книги из стейта
    final selectedBooks = BlocProvider.of<StepCubit>(context)
        .state
        .selectedBooks;
    _addedBooks.addAll(selectedBooks);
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
              BlocProvider.of<StepCubit>(context).goBack();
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
                BlocProvider.of<StepCubit>(context).addBook(book);
                _searchController?.clear();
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
                    controller: controller,
                    focusNode: focusNode,
                    decoration: const InputDecoration(
                      labelText: 'Название книги',
                      hintText: 'Начните вводить название...',
                      prefixIcon: Icon(Icons.search),
                      border: OutlineInputBorder(),
                    ),
                    onSubmitted: (_) {
                      controller.clear();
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
          Expanded(
            child: _addedBooks.isEmpty
                ? Center(
                    child: Padding(
                      padding: const EdgeInsets.symmetric(vertical: 24),
                      child: Text(
                        'Пока ничего не добавлено',
                        style: theme.textTheme.bodyMedium?.copyWith(
                          color: theme.colorScheme.onSurfaceVariant,
                        ),
                      ),
                    ),
                  )
                : ListView(
                    children: _addedBooks.toList().reversed.take(6).map((book) {
                      return Card(
                        margin: const EdgeInsets.symmetric(vertical: 4),
                        child: ListTile(
                          leading: Icon(
                            Icons.book,
                            color: Theme.of(context).primaryColor,
                          ),
                          title: Text(book),
                          trailing: IconButton(
                            icon: const Icon(Icons.delete_outline),
                            onPressed: () {
                              setState(() {
                                _addedBooks.remove(book);
                                BlocProvider.of<StepCubit>(context)
                                    .removeBook(book);
                              });
                            },
                          ),
                        ),
                      );
                    }).toList(),
                  ),
          ),
          Row(
            children: [
              MainButton(
                onPressed: () {
                  if (_addedBooks.length > 5) {
                    context.pushReplacement('/home');
                  } else {
                    BlocProvider.of<StepCubit>(context)
                        .toAddCategories(skipLibrary: false);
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
