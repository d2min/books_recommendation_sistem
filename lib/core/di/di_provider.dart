import 'package:diplom_magister/core/di/di_container.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

extension DiProvider on BuildContext {
  T inject<T extends Object>() =>
      Provider.of<DiContainer>(this, listen: false).get<T>();
}
