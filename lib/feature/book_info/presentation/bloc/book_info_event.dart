sealed class BookInfoEvent {
  const BookInfoEvent();

  factory BookInfoEvent.load() => BookInfoEventLoad();
  factory BookInfoEvent.addToLibrary() => BookInfoEventAddToLibrary();
  factory BookInfoEvent.setRate() => BookInfoEventSetRate();
}

class BookInfoEventLoad extends BookInfoEvent {
  const BookInfoEventLoad();
}

class BookInfoEventAddToLibrary extends BookInfoEvent {
  const BookInfoEventAddToLibrary();
}

class BookInfoEventSetRate extends BookInfoEvent {
  const BookInfoEventSetRate();
}
