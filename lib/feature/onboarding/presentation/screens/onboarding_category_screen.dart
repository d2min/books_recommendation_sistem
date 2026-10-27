import 'package:diplom_magister/core/router_config/routes.dart';
import 'package:diplom_magister/core/style/app_text_styles.dart';
import 'package:diplom_magister/core/widgets/buttons/main_button.dart';
import 'package:diplom_magister/feature/onboarding/presentation/bloc/step_cubit/step_cubit.dart';
import 'package:diplom_magister/feature/onboarding/presentation/widgets/onboarding_tag_chip.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

class OnboardingCategoryScreen extends StatefulWidget {
  const OnboardingCategoryScreen({super.key});

  static Widget getScreen() => const OnboardingCategoryScreen();

  @override
  State<OnboardingCategoryScreen> createState() =>
      _OnboardingCategoryScreenState();
}

class _OnboardingCategoryScreenState extends State<OnboardingCategoryScreen> {
  final Set<String> _selectedGenres = {};

  static const _genres = [
    _TagData('🚀', 'Фантастика'),
    _TagData('🔍', 'Детектив'),
    _TagData('💕', 'Роман'),
    _TagData('🐉', 'Фэнтези'),
    _TagData('🧠', 'Научпоп'),
    _TagData('👻', 'Ужасы'),
    _TagData('📜', 'Классика'),
    _TagData('🎭', 'Драма'),
    _TagData('📖', 'Поэзия'),
    _TagData('🧬', 'Биография'),
    _TagData('⚔️', 'История'),
    _TagData('💼', 'Бизнес'),
    _TagData('🧘', 'Психология'),
    _TagData('🌍', 'Путешествия'),
    _TagData('👶', 'Детские'),
    _TagData('🎨', 'Искусство'),
  ];

  bool get _canContinue => _selectedGenres.length > 3;

  void _onContinue() {
    context.pushReplacement(Routes.homeRoute.path);

    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        behavior: SnackBarBehavior.floating,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(16),
        ),
        content: Center(
          child: Text(
            'Жанры сохранены',
            style: Theme.of(context).textTheme.bodyMediumRegular,
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return Scaffold(
      backgroundColor: theme.colorScheme.surface,
      body: SafeArea(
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
            Expanded(
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 20),
                child: SingleChildScrollView(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const SizedBox(height: 8),
                      Text(
                        'Что вам интересно?',
                        style: theme.textTheme.headlineSmallExtraBold,
                      ),
                      const SizedBox(height: 6),
                      Text(
                        'Выберите жанры и форматы, чтобы мы подобрали '
                        'идеальные книги для вас.',
                        style: theme.textTheme.bodyMediumRegular.copyWith(
                          color: theme.colorScheme.onSurfaceVariant,
                        ),
                      ),
                      const SizedBox(height: 12),
                      AnimatedOpacity(
                        opacity: _selectedGenres.isNotEmpty ? 1 : 0,
                        duration: Durations.medium1,
                        child: Text(
                          'Категорий ${_selectedGenres.length} / 4',
                          style: theme.textTheme.bodyMediumSemiBold.copyWith(
                            color: _selectedGenres.length < 4
                                ? theme.colorScheme.error
                                : theme.colorScheme.tertiary,
                          ),
                        ),
                      ),
                      const SizedBox(height: 14),
                      _TagGrid(
                        tags: _genres,
                        selected: _selectedGenres,
                        onToggle: (tag) => setState(() {
                          _selectedGenres.contains(tag)
                              ? _selectedGenres.remove(tag)
                              : _selectedGenres.add(tag);
                        }),
                      ),
                    ],
                  ),
                ),
              ),
            ),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 20),
              child: Row(
                children: [
                  MainButton(
                    onPressed: () {
                      _onContinue();
                    },
                    text: "Продолжить",
                    isActive: _canContinue,
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _TagGrid extends StatelessWidget {
  final List<_TagData> tags;
  final Set<String> selected;
  final ValueChanged<String> onToggle;

  const _TagGrid({
    required this.tags,
    required this.selected,
    required this.onToggle,
  });

  @override
  Widget build(BuildContext context) {
    return Wrap(
      spacing: 12,
      runSpacing: 12,
      children: tags.map((t) {
        final isSelected = selected.contains(t.label);

        return OnboardingTagChip(
          emoji: t.emoji,
          label: t.label,
          isSelected: isSelected,
          onTap: () => onToggle(t.label),
        );
      }).toList(),
    );
  }
}

class _TagData {
  final String emoji;
  final String label;
  const _TagData(this.emoji, this.label);
}
