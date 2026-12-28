cmake_minimum_required(VERSION 3.16)

project(SINGULARITY_Exchange LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_executable(exchange
    exchange/src/main.cpp
    exchange/src/Order.cpp
    exchange/src/OrderBook.cpp
    exchange/src/MatchingEngine.cpp
)

target_include_directories(exchange PRIVATE
    exchange/include
)

target_compile_options(exchange PRIVATE
    -Wall
    -Wextra
)
