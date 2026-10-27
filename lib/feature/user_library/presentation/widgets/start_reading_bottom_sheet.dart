import 'package:diplom_magister/core/style/app_text_styles.dart';
import 'package:flutter/material.dart';

class StartReadingBottomSheet extends StatelessWidget {
  final VoidCallback onConfirm;

  const StartReadingBottomSheet({
    super.key,
    required this.onConfirm,
  });

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      child: SizedBox(
        width: MediaQuery.widthOf(context),
        child: Padding(
          padding: const EdgeInsets.only(top: 20),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(
                'Вы уже читаете?',
                style: Theme.of(context).textTheme.titleMediumRegular,
              ),
              const SizedBox(height: 18),
              TextButton(
                key: const ValueKey('start-reading-confirm'),
                onPressed: onConfirm,
                child: const Text('Читаю'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
