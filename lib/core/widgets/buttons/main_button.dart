import 'package:diplom_magister/core/style/app_text_styles.dart';
import 'package:diplom_magister/core/widgets/buttons/default_button.dart';
import 'package:flutter/material.dart';

class MainButton extends StatelessWidget {
  final VoidCallback onPressed;
  final String? text;
  final Widget? child;
  final bool isEpended;
  final bool isActive;

  const MainButton({
    super.key,
    required this.onPressed,
    this.child,
    this.text,
    this.isEpended = true,
    this.isActive = true,
  }) : assert(child != null || text != null);

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colorScheme = theme.colorScheme;
    final Widget button = DefaultButton(
      onPressed: isActive ? onPressed : null,
      text: text,
      buttonStyle: ElevatedButton.styleFrom(
        backgroundColor: isActive
            ? colorScheme.primary
            : colorScheme.surfaceContainerHighest,
        foregroundColor: isActive
            ? colorScheme.onPrimary
            : colorScheme.onSurfaceVariant,
      ),
      textStyle: theme.textTheme.titleMediumRegular.copyWith(
        color: isActive ? colorScheme.onPrimary : colorScheme.onSurfaceVariant,
      ),
      child: child,
    );

    return isEpended ? Expanded(child: button) : button;
  }
}
