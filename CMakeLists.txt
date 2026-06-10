cmake_minimum_required(VERSION 3.21)

project(LootRadar LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_AUTOMOC ON)
set(CMAKE_AUTORCC ON)
set(CMAKE_AUTOUIC ON)

find_package(Qt6 COMPONENTS
    Core
    Gui
    Qml
    Network
    REQUIRED
)

add_executable(${PROJECT_NAME}
    main.cpp
    giveawaymodel.h
    giveawaymodel.cpp
    qml.qrc
)

target_link_libraries(${PROJECT_NAME} PRIVATE
    Qt6::Core
    Qt6::Gui
    Qt6::Qml
    Qt6::Network
)
