import 'package:flutter/material.dart';

class DefaultButton extends StatelessWidget {
  final VoidCallback? onPressed;
  final String? text;
  final Widget? child;
  final ButtonStyle buttonStyle;
  final TextStyle textStyle;

  const DefaultButton({
    super.key,
    required this.onPressed,
    this.text,
    this.child,
    required this.buttonStyle,
    required this.textStyle,
  });

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      height: 54,
      child: ElevatedButton(
        onPressed: onPressed,
        style: buttonStyle.merge(
          FilledButton.styleFrom(
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(16),
            ),
          ),
        ),
        child: child ?? Text(text!, style: textStyle),
      ),
    );
  }
}
