class DiContainer {
  final Map<Type, Object> _services = {};

  void register<T extends Object>(T instance) {
    _services[T] = instance;
  }

  T get<T extends Object>() {
    final service = _services[T];

    if (service == null) {
      throw Exception('Service $T not registered');
    }

    return service as T;
  }
}