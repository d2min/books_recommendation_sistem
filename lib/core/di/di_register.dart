import 'package:diplom_magister/core/di/di_container.dart';
import 'package:diplom_magister/feature/home/data/datasource/home_remote_datasource.dart';
import 'package:diplom_magister/feature/home/data/repository/home_repository_impl.dart';
import 'package:diplom_magister/feature/home/domain/usecase/get_home_books_use_case.dart';

class DiRegister {
  const DiRegister();

  static DiContainer initRegister() {
    final DiContainer diContainer = DiContainer();

    //? DataSourceImpl
    diContainer.register<HomeRemoteDataSourceImpl>(HomeRemoteDataSourceImpl());

    //? RepositoryImpl
    diContainer.register<HomeRepositoryImpl>(
      HomeRepositoryImpl(
        remoteDataSource: diContainer.get<HomeRemoteDataSourceImpl>(),
      ),
    );

    //? UserCase
    diContainer.register<GetHomeBooksUseCase>(
      GetHomeBooksUseCase(
        repository: diContainer.get<HomeRepositoryImpl>(),
      ),
    );

    return diContainer;
  }
}
