import 'package:diplom_magister/feature/home/presentation/utils/home_greeting.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  test('returns the morning greeting from 05:00 through 11:59', () {
    expect(
      homeGreetingFor(DateTime(2025, 1, 1, 5)),
      'Доброе утро, пора искать свои книги',
    );
    expect(
      homeGreetingFor(DateTime(2025, 1, 1, 11, 59)),
      'Доброе утро, пора искать свои книги',
    );
  });

  test('returns the daytime greeting from 12:00 through 16:59', () {
    expect(
      homeGreetingFor(DateTime(2025, 1, 1, 12)),
      'Добрый день, пора искать свои книги',
    );
    expect(
      homeGreetingFor(DateTime(2025, 1, 1, 16, 59)),
      'Добрый день, пора искать свои книги',
    );
  });

  test('returns the evening greeting from 17:00 through 22:59', () {
    expect(
      homeGreetingFor(DateTime(2025, 1, 1, 17)),
      'Добрый вечер, пора искать свои книги',
    );
    expect(
      homeGreetingFor(DateTime(2025, 1, 1, 22, 59)),
      'Добрый вечер, пора искать свои книги',
    );
  });

  test('returns the night greeting from 23:00 through 04:59', () {
    expect(
      homeGreetingFor(DateTime(2025, 1, 1, 23)),
      'Доброй ночи, пора искать свои книги',
    );
    expect(
      homeGreetingFor(DateTime(2025, 1, 1, 4, 59)),
      'Доброй ночи, пора искать свои книги',
    );
  });
}
