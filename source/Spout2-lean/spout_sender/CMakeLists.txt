cmake_minimum_required(VERSION 3.15)
project(SpoutSender CXX)

set(CMAKE_CXX_STANDARD 17)

# Spout comes from the install tree this repository produces. Point CMake at it:
#   -DCMAKE_PREFIX_PATH=<repo>/lib/Spout2-lean/vs2022-x64-release
# scripts/Spout2-lean-build.py passes the prefix matching the configuration.
#
# Deliberately no fallback to ../INSTALL: that is upstream's committed sample
# install tree, and its spout2-targets-*.cmake name library files upstream
# stripped, so it configures fine and then fails to link.
find_package(spout2 CONFIG REQUIRED)

add_executable(SpoutSender main.cpp)
target_link_libraries(SpoutSender PRIVATE
    Spout2::SpoutLibrary
    opengl32
)

# Put SpoutLibrary.dll next to the exe so it runs directly from the build tree.
add_custom_command(TARGET SpoutSender POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E copy_if_different
        "$<TARGET_FILE:Spout2::SpoutLibrary>"
        "$<TARGET_FILE_DIR:SpoutSender>/SpoutLibrary.dll")

# Installed next to Spout.dll and SpoutLibrary.dll in the prefix's bin/.
install(TARGETS SpoutSender RUNTIME DESTINATION bin)
