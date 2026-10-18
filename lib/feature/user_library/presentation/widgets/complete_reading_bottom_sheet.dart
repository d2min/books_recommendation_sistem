import 'package:flutter/material.dart';

class CompleteReadingBottomSheet extends StatefulWidget {
  final double initialRating;
  final String confirmLabel;
  final ValueChanged<double> onComplete;
  final VoidCallback onCancel;

  const CompleteReadingBottomSheet({
    super.key,
    this.initialRating = 0,
    this.confirmLabel = 'Прочитал',
    required this.onComplete,
    required this.onCancel,
  });

  @override
  State<CompleteReadingBottomSheet> createState() =>
      _CompleteReadingBottomSheetState();
}

class _CompleteReadingBottomSheetState
    extends State<CompleteReadingBottomSheet> {
  late double _rating;

  @override
  void initState() {
    super.initState();
    _rating = widget.initialRating;
  }

  @override
  Widget build(BuildContext context) {
    final primary = Theme.of(context).colorScheme.primary;

    return SafeArea(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(20, 24, 20, 16),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: List.generate(5, (index) {
                final value = index + 1.0;

                return IconButton(
                  key: ValueKey('rating-star-${index + 1}'),
                  tooltip: 'Оценка ${index + 1}',
                  onPressed: () => setState(() => _rating = value),
                  icon: Icon(
                    value <= _rating ? Icons.star : Icons.star_border,
                    color: primary,
                  ),
                );
              }),
            ),
            const SizedBox(height: 12),
            Row(
              children: [
                Expanded(
                  child: TextButton(
                    key: const ValueKey('complete-reading-cancel'),
                    onPressed: widget.onCancel,
                    child: const Text('Отмена'),
                  ),
                ),
                Expanded(
                  child: TextButton(
                    key: const ValueKey('complete-reading-confirm'),
                    onPressed: _rating == 0
                        ? null
                        : () => widget.onComplete(_rating),
                    child: Text(widget.confirmLabel),
                  ),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
