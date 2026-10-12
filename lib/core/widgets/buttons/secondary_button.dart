import 'package:diplom_magister/core/widgets/buttons/default_button.dart';
import 'package:flutter/material.dart';

class SecondaryButton extends StatelessWidget {
  final VoidCallback onPressed;
  final String? text;
  final Widget? child;
  final bool isEpended;

  const SecondaryButton({
    super.key,
    required this.onPressed,
    this.child,
    this.text,
    this.isEpended = true,
  }) : assert(child != null || text != null);

  @override
  Widget build(BuildContext context) {
    final Widget button = DefaultButton(
      onPressed: onPressed,
      text: text,
      buttonStyle: ElevatedButton.styleFrom(
        backgroundColor: Colors.white,
        side: const BorderSide(color: Colors.brown, width: 1),
      ),
      textStyle: TextStyle(color: Colors.brown, fontSize: 20),
      child: child,
    );

    return isEpended ? Expanded(child: button) : button;
  }
}
