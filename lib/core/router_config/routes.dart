class Routes {
  const Routes._();

  static const homeRoute = _Route(
    name: 'home',
    path: '/',
  );

  static const bookInfoRoute = _Route(
    name: 'bookInfo',
    path: '/book-info/:id',
  );

  static const onboardingRoute = _Route(
    name: 'onboarding',
    path: '/onboarding',
  );
}

class _Route {
  final String name;
  final String path;

  const _Route({
    required this.name,
    required this.path,
  });

  String location({Map<String, String> pathParameters = const {}}) {
    var location = path;

    for (final MapEntry<String, String> parameter in pathParameters.entries) {
      location = location.replaceAll(
        ':${parameter.key}',
        Uri.encodeComponent(parameter.value),
      );
    }

    return location;
  }
}
