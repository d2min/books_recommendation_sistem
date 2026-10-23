import 'package:diplom_magister/feature/books_line/domain/entities/book_line_entity.dart';
import 'package:diplom_magister/feature/books_line/presentation/bloc/book_line_state.dart';
import 'package:diplom_magister/feature/books_line/presentation/widgets/books_line_book_card.dart';
import 'package:flutter/material.dart';

class BooksLineSwipeCard extends StatefulWidget {
  final BookLineEntity book;
  final bool isAnimating;
  final BooksLineSwipeDirection? swipeDirection;
  final VoidCallback onAnimationCompleted;

  const BooksLineSwipeCard({
    super.key,
    required this.book,
    required this.isAnimating,
    required this.swipeDirection,
    required this.onAnimationCompleted,
  });

  @override
  State<BooksLineSwipeCard> createState() => _BooksLineSwipeCardState();
}

class _BooksLineSwipeCardState extends State<BooksLineSwipeCard>
    with SingleTickerProviderStateMixin {
  late final AnimationController _animationController;
  late final Animation<double> _slideAnimation;

  double get directionFactor =>
      widget.swipeDirection == BooksLineSwipeDirection.right ? 1 : -1;
  double get rotationAngle =>
      directionFactor * 0.1 * (widget.isAnimating ? _slideAnimation.value : 0);

  @override
  void initState() {
    super.initState();

    _animationController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 360),
    );
    _slideAnimation = CurvedAnimation(
      parent: _animationController,
      curve: Curves.easeOut,
    );
  }

  @override
  void didUpdateWidget(covariant BooksLineSwipeCard oldWidget) {
    super.didUpdateWidget(oldWidget);

    if (widget.isAnimating && !oldWidget.isAnimating) {
      _playSwipeAnimation();
    }
  }

  @override
  void dispose() {
    _animationController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return LayoutBuilder(
      builder: (context, constraints) {
        return AnimatedBuilder(
          animation: _animationController,
          builder: (context, child) {
            Offset slideOffset = Offset(
              constraints.maxWidth *
                  (widget.isAnimating ? _slideAnimation.value : 0) *
                  directionFactor,
              0,
            );

            return Stack(
              clipBehavior: Clip.none,
              children: [
                if (widget.isAnimating)
                  Positioned.fill(
                    child: Center(
                      child: Container(
                        key: const ValueKey('books-line-glow'),
                        width: 1,
                        height: 1,
                        decoration: BoxDecoration(
                          shape: BoxShape.circle,
                          color: _glowColor(
                            theme.colorScheme,
                            widget.swipeDirection!,
                          ).withValues(alpha: 0.8),
                          boxShadow: [
                            //? Среднее свечение
                            BoxShadow(
                              color: _glowColor(
                                theme.colorScheme,
                                widget.swipeDirection!,
                              ).withValues(alpha: 0.4),
                              blurRadius: 80,
                              spreadRadius: 80,
                            ),
                            //? Внешнее мягкое свечение
                            BoxShadow(
                              color: _glowColor(
                                theme.colorScheme,
                                widget.swipeDirection!,
                              ).withValues(alpha: 0.3),
                              blurRadius: 80,
                              spreadRadius: 170,
                            ),
                          ],
                        ),
                      ),
                    ),
                  ),
                Transform.translate(
                  key: const ValueKey('books-line-swipe-transform'),
                  offset: slideOffset,
                  child: Transform.rotate(
                    angle: rotationAngle,
                    child: child,
                  ),
                ),
              ],
            );
          },
          child: BooksLineBookCard(book: widget.book),
        );
      },
    );
  }

  void _playSwipeAnimation() {
    _animationController.forward(from: 0).whenComplete(() {
      if (mounted && widget.isAnimating) {
        widget.onAnimationCompleted();
      }
    });
  }

  Color _glowColor(ColorScheme colorScheme, BooksLineSwipeDirection direction) {
    return direction == BooksLineSwipeDirection.right
        ? colorScheme.tertiary
        : colorScheme.error;
  }
}
