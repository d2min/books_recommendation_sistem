import 'package:diplom_magister/core/di/di_container.dart';
import 'package:diplom_magister/feature/book_info/data/datasource/book_info_datasource.dart';
import 'package:diplom_magister/feature/book_info/data/repository/book_info_repository_impl.dart';
import 'package:diplom_magister/feature/book_info/domain/usecase/add_to_library_book_info_usercase.dart';
import 'package:diplom_magister/feature/book_info/domain/usecase/get_book_info_user_case.dart';
import 'package:diplom_magister/feature/book_info/domain/usecase/set_rate_book_info_user_case.dart';
import 'package:diplom_magister/feature/books_line/data/datasource/books_line_remote_datasource.dart';
import 'package:diplom_magister/feature/books_line/data/repository/books_line_repository_impl.dart';
import 'package:diplom_magister/feature/books_line/domain/usecase/get_books_line_usecase.dart';
import 'package:diplom_magister/feature/books_line/domain/usecase/get_more_books_line_usecase.dart';
import 'package:diplom_magister/feature/books_line/domain/usecase/post_status_books_line_usercase.dart';
import 'package:diplom_magister/feature/home/data/datasource/home_remote_datasource.dart';
import 'package:diplom_magister/feature/home/data/repository/home_repository_impl.dart';
import 'package:diplom_magister/feature/home/domain/usecase/get_home_books_use_case.dart';
import 'package:diplom_magister/feature/user_library/data/datasource/user_library_remote_datasource.dart';
import 'package:diplom_magister/feature/user_library/data/repository/user_library_repository_impl.dart';
import 'package:diplom_magister/feature/user_library/domain/usecase/complete_book_use_case.dart';
import 'package:diplom_magister/feature/user_library/domain/usecase/get_user_library_books_use_case.dart';
import 'package:diplom_magister/feature/user_library/domain/usecase/move_book_to_reading_use_case.dart';
import 'package:diplom_magister/feature/user_library/domain/usecase/update_book_rating_use_case.dart';

class DiRegister {
  const DiRegister();

  static DiContainer initRegister() {
    final DiContainer diContainer = DiContainer();

    //? DataSourceImpl
    diContainer.register<BooksLineRemoteDatasourceImpl>(
      BooksLineRemoteDatasourceImpl(),
    );
    diContainer.register<HomeRemoteDataSourceImpl>(HomeRemoteDataSourceImpl());
    diContainer.register<UserLibraryRemoteDataSourceImpl>(
      UserLibraryRemoteDataSourceImpl(),
    );
    diContainer.register<BookInfoDatasourceImpl>(BookInfoDatasourceImpl());

    //? RepositoryImpl
    diContainer.register<BooksLineRepositoryImpl>(
      BooksLineRepositoryImpl(
        booksLineRemoteDatasource: diContainer
            .get<BooksLineRemoteDatasourceImpl>(),
      ),
    );
    diContainer.register<HomeRepositoryImpl>(
      HomeRepositoryImpl(
        remoteDataSource: diContainer.get<HomeRemoteDataSourceImpl>(),
      ),
    );
    diContainer.register<UserLibraryRepositoryImpl>(
      UserLibraryRepositoryImpl(
        remoteDataSource: diContainer.get<UserLibraryRemoteDataSourceImpl>(),
      ),
    );
    diContainer.register<BookInfoRepositoryImpl>(
      BookInfoRepositoryImpl(
        bookInfoDatasourceImpl: diContainer.get<BookInfoDatasourceImpl>(),
      ),
    );

    //? UserCase
    diContainer.register<GetBooksLineUsecase>(
      GetBooksLineUsecase(
        booksLineRepository: diContainer.get<BooksLineRepositoryImpl>(),
      ),
    );
    diContainer.register<GetMoreBooksLineUsecase>(
      GetMoreBooksLineUsecase(
        booksLineRepository: diContainer.get<BooksLineRepositoryImpl>(),
      ),
    );
    diContainer.register<PostStatusBooksLineUsecase>(
      PostStatusBooksLineUsecase(
        booksLineRepository: diContainer.get<BooksLineRepositoryImpl>(),
      ),
    );
    diContainer.register<GetHomeBooksUseCase>(
      GetHomeBooksUseCase(
        repository: diContainer.get<HomeRepositoryImpl>(),
      ),
    );
    diContainer.register<GetUserLibraryBooksUseCase>(
      GetUserLibraryBooksUseCase(
        repository: diContainer.get<UserLibraryRepositoryImpl>(),
      ),
    );
    diContainer.register<MoveBookToReadingUseCase>(
      MoveBookToReadingUseCase(
        repository: diContainer.get<UserLibraryRepositoryImpl>(),
      ),
    );
    diContainer.register<CompleteBookUseCase>(
      CompleteBookUseCase(
        repository: diContainer.get<UserLibraryRepositoryImpl>(),
      ),
    );
    diContainer.register<UpdateBookRatingUseCase>(
      UpdateBookRatingUseCase(
        repository: diContainer.get<UserLibraryRepositoryImpl>(),
      ),
    );
    diContainer.register<AddToLibraryBookInfoUserCase>(
      AddToLibraryBookInfoUserCase(
        bookInfoRepository: diContainer.get<BookInfoRepositoryImpl>(),
      ),
    );
    diContainer.register<SetRateBookInfoUserCase>(
      SetRateBookInfoUserCase(
        bookInfoRepository: diContainer.get<BookInfoRepositoryImpl>(),
      ),
    );
    diContainer.register<GetBookInfoUserCase>(
      GetBookInfoUserCase(
        bookInfoRepository: diContainer.get<BookInfoRepositoryImpl>(),
      ),
    );

    return diContainer;
  }
}
