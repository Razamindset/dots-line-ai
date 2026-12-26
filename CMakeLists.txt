cmake_minimum_required(VERSION 3.16)
project(dots_line_ai VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# Core library: board, move generation, evaluation, search, and engine protocol
add_library(dots_line_core
    src/board.cpp
    src/evaluator.cpp
    src/protocol.cpp
    src/search.cpp
)

target_include_directories(dots_line_core
    PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include
)

if(MSVC)
    target_compile_options(dots_line_core PRIVATE /W4)
else()
    target_compile_options(dots_line_core PRIVATE -Wall -Wextra -Wpedantic)
endif()

# Main demo executable
add_executable(dots_line_ai
    src/main.cpp
)
target_link_libraries(dots_line_ai PRIVATE dots_line_core)

# Unit tests
enable_testing()
add_executable(test_board
    tests/test_board.cpp
)
target_link_libraries(test_board PRIVATE dots_line_core)
add_test(NAME BoardAndMoveGenTests COMMAND test_board)

add_executable(test_evaluator
    tests/test_evaluator.cpp
)
target_link_libraries(test_evaluator PRIVATE dots_line_core)
add_test(NAME EvaluatorTests COMMAND test_evaluator)

add_executable(test_protocol
    tests/test_protocol.cpp
)
target_link_libraries(test_protocol PRIVATE dots_line_core)
add_test(NAME ProtocolTests COMMAND test_protocol)

add_executable(test_search
    tests/test_search.cpp
)
target_link_libraries(test_search PRIVATE dots_line_core)
add_test(NAME SearchTests COMMAND test_search)
