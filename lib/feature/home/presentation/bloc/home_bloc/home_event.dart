sealed class HomeEvent {
  const HomeEvent();

  factory HomeEvent.load() => HomeEventLoad();
}

class HomeEventLoad extends HomeEvent {
  const HomeEventLoad();
}
