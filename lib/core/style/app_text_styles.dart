import 'package:flutter/material.dart';

extension AppTextStyles on TextTheme {
  TextStyle get headlineMediumBold =>
      headlineMedium!.copyWith(fontWeight: FontWeight.w700);

  TextStyle get title20Bold => titleLarge!.copyWith(
    fontSize: 20,
    fontWeight: FontWeight.w700,
  );

  TextStyle get headlineSmallExtraBold =>
      headlineSmall!.copyWith(fontWeight: FontWeight.w800);

  TextStyle get headlineSmallBold =>
      headlineSmall!.copyWith(fontWeight: FontWeight.w700);

  TextStyle get titleMediumRegular => titleMedium!;

  TextStyle get titleMediumSemiBold =>
      titleMedium!.copyWith(fontWeight: FontWeight.w600);

  TextStyle get titleMediumBold =>
      titleMedium!.copyWith(fontWeight: FontWeight.w700);

  TextStyle get bodyMediumRegular => bodyMedium!;

  TextStyle get bodyMediumSemiBold =>
      bodyMedium!.copyWith(fontWeight: FontWeight.w600);

  TextStyle get bodyLargeRegular => bodyLarge!;

  TextStyle get bodySmallRegular => bodySmall!;

  TextStyle get labelLargeMedium => labelLarge!;

  TextStyle get labelLargeBold =>
      labelLarge!.copyWith(fontWeight: FontWeight.w700);

  TextStyle get labelMediumMedium => labelMedium!;

  TextStyle get titleSmallMedium => titleSmall!;

  TextStyle get titleSmallSemiBold =>
      titleSmall!.copyWith(fontWeight: FontWeight.w600);

  TextStyle get body16Regular => bodyMedium!.copyWith(fontSize: 16);
}
