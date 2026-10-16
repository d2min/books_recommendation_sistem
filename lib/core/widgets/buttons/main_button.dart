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
    final Widget button = DefaultButton(
      onPressed: isActive ? onPressed : null,
      text: text,
      buttonStyle: ElevatedButton.styleFrom(
        backgroundColor: isActive
            ? Theme.of(context).primaryColor
            : Theme.of(context).primaryColor.withAlpha(50),
      ),
      textStyle: TextStyle(color: Colors.white, fontSize: 20),
      child: child,
    );

    return isEpended ? Expanded(child: button) : button;
  }
}
