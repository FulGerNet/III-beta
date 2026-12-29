cmake_minimum_required(VERSION 3.15)
project(DarkelStoryTests LANGUAGES CXX)
add_executable(darkel_story_test main.cpp)
target_compile_features(darkel_story_test PRIVATE cxx_std_17)
