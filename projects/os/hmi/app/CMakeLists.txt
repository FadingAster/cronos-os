cmake_minimum_required(VERSION 3.16)
project(cronos-hmi LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(Qt6 REQUIRED COMPONENTS DBus Gui Qml Quick Test)

# Fronteira com o Cronos Core: clientes Qt D-Bus em C++ mínimo.
add_library(cronos-core-client STATIC
    ipc/coreclient.cpp ipc/coreclient.h
    ipc/portasclient.cpp ipc/portasclient.h
    ipc/carroceriaclient.cpp ipc/carroceriaclient.h)
target_include_directories(cronos-core-client PUBLIC ipc)
target_link_libraries(cronos-core-client PUBLIC Qt6::DBus)

add_executable(cronos-hmi main.cpp)
qt_add_resources(cronos-hmi qml PREFIX / BASE qml
    FILES qml/Main.qml qml/PainelUptime.qml qml/PainelPortas.qml qml/PainelCarroceria.qml
          qml/Botao.qml)
target_link_libraries(cronos-hmi PRIVATE cronos-core-client Qt6::Gui Qt6::Qml Qt6::Quick)

foreach(teste tst_coreclient tst_portasclient tst_carroceriaclient)
    add_executable(${teste} testes/${teste}.cpp)
    target_link_libraries(${teste} PRIVATE cronos-core-client Qt6::Test)
endforeach()

# Painel de desenvolvimento (OS-006): executável separado, fora da HMI do produto.
add_library(cronos-simulador-client STATIC dev/simuladorclient.cpp dev/simuladorclient.h)
target_include_directories(cronos-simulador-client PUBLIC dev)
target_link_libraries(cronos-simulador-client PUBLIC Qt6::DBus)

add_executable(cronos-painel-dev dev/main.cpp)
qt_add_resources(cronos-painel-dev painel PREFIX / BASE dev FILES dev/PainelDev.qml)
target_link_libraries(cronos-painel-dev PRIVATE cronos-simulador-client Qt6::Gui Qt6::Qml Qt6::Quick)

add_executable(tst_simuladorclient testes/tst_simuladorclient.cpp)
target_link_libraries(tst_simuladorclient PRIVATE cronos-simulador-client Qt6::Test)
