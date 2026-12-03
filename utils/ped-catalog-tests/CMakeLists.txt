cmake_minimum_required(VERSION 3.15)
project(PedCatalogCheck LANGUAGES CXX)
add_executable(ped_catalog_check main.cpp)
target_compile_features(ped_catalog_check PRIVATE cxx_std_17)
