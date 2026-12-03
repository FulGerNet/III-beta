cmake_minimum_required(VERSION 3.15)
project(DirectoryCheck LANGUAGES CXX)
# Compile the real implementation with only its engine includes replaced by a
# small I/O shim. No window, renderer, game initialization or game process runs.
file(READ "${CMAKE_CURRENT_SOURCE_DIR}/../../src/core/Directory.cpp" DIRECTORY_SOURCE)
foreach(HEADER common.h General.h FileMgr.h)
    string(REPLACE "#include \"${HEADER}\"" "" DIRECTORY_SOURCE "${DIRECTORY_SOURCE}")
endforeach()
file(WRITE "${CMAKE_CURRENT_BINARY_DIR}/DirectoryUnderTest.cpp" "#include \"Shim.h\"\n${DIRECTORY_SOURCE}")
add_executable(directory_check main.cpp "${CMAKE_CURRENT_BINARY_DIR}/DirectoryUnderTest.cpp")
target_include_directories(directory_check PRIVATE . ../../src/core)
target_compile_definitions(directory_check PRIVATE FIX_BUGS NDEBUG)
target_compile_features(directory_check PRIVATE cxx_std_17)
