sealed class BooksLineEvent {
  const BooksLineEvent();

  factory BooksLineEvent.load() => const BooksLineEventLoad();
  factory BooksLineEvent.loadMore() => const BooksLineEventLoadMore();
  factory BooksLineEvent.setStatus({required bool isInterested}) =>
      BooksLineEventSetStatus(isInterested: isInterested);
  factory BooksLineEvent.animationCompleted() =>
      const BooksLineEventAnimationCompleted();
}

class BooksLineEventLoad extends BooksLineEvent {
  const BooksLineEventLoad();
}

class BooksLineEventLoadMore extends BooksLineEvent {
  const BooksLineEventLoadMore();
}

class BooksLineEventSetStatus extends BooksLineEvent {
  final bool isInterested;

  const BooksLineEventSetStatus({required this.isInterested});
}

class BooksLineEventAnimationCompleted extends BooksLineEvent {
  const BooksLineEventAnimationCompleted();
}
