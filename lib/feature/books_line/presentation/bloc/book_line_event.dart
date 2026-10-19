sealed class BooksLineEvent {
  const BooksLineEvent();

  factory BooksLineEvent.load() => BooksLineEventLoad();
  factory BooksLineEvent.loadMore() => BooksLineEventLoadMore();
}

class BooksLineEventLoad extends BooksLineEvent {
  const BooksLineEventLoad();
}

class BooksLineEventLoadMore extends BooksLineEvent {
  const BooksLineEventLoadMore();
}

class BooksLineEventSetStatus extends BooksLineEvent {
  const BooksLineEventSetStatus();
}
