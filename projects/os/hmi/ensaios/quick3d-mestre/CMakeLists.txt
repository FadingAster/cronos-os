cmake_minimum_required(VERSION 3.16)
project(cronos_q3d LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(Qt6 REQUIRED COMPONENTS Gui Quick)

add_executable(cronos-q3d main.cpp)
target_link_libraries(cronos-q3d PRIVATE Qt6::Gui Qt6::Quick)
