import 'package:diplom_magister/core/style/app_text_styles.dart';
import 'package:diplom_magister/core/widgets/buttons/default_button.dart';
import 'package:flutter/material.dart';

class SecondaryButton extends StatelessWidget {
  final VoidCallback onPressed;
  final String? text;
  final Widget? child;
  final bool isEpended;
  final bool isActive;

  const SecondaryButton({
    super.key,
    required this.onPressed,
    this.child,
    this.text,
    this.isEpended = true,
    this.isActive = true,
  }) : assert(child != null || text != null);

  @override
  Widget build(BuildContext context) {
    final colorScheme = Theme.of(context).colorScheme;
    final Widget button = DefaultButton(
      onPressed: isActive ? onPressed : null,
      text: text,
      buttonStyle: ElevatedButton.styleFrom(
        backgroundColor: colorScheme.surface,
        foregroundColor: colorScheme.onSurface,
        side: BorderSide(color: colorScheme.outline),
      ),
      textStyle: Theme.of(context).textTheme.titleMediumRegular.copyWith(
        color: colorScheme.onSurface,
      ),
      child: child,
    );

    return isEpended ? Expanded(child: button) : button;
  }
}
