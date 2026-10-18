String homeGreetingFor(DateTime dateTime) {
  final hour = dateTime.hour;
  final greeting = switch (hour) {
    >= 5 && < 12 => 'Доброе утро',
    >= 12 && < 17 => 'Добрый день',
    >= 17 && < 23 => 'Добрый вечер',
    _ => 'Доброй ночи',
  };

  return '$greeting, пора искать свои книги';
}
