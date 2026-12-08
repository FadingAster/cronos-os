cmake_minimum_required(VERSION 3.16)
project(cronos-hmi LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(Qt6 REQUIRED COMPONENTS DBus Gui Qml Quick Test)

add_library(cronos-core-client STATIC coreclient.cpp coreclient.h)
target_link_libraries(cronos-core-client PUBLIC Qt6::DBus)

add_executable(cronos-hmi main.cpp)
qt_add_resources(cronos-hmi qml PREFIX / FILES Main.qml)
target_link_libraries(cronos-hmi PRIVATE cronos-core-client Qt6::Gui Qt6::Qml Qt6::Quick)

add_executable(tst_coreclient tst_coreclient.cpp)
target_link_libraries(tst_coreclient PRIVATE cronos-core-client Qt6::Test)
