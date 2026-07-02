cmake_minimum_required(VERSION 3.16)
project(miniz LANGUAGES C)

add_library(miniz miniz.c miniz.h)
target_include_directories(miniz PUBLIC
    "$<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}>"
    "$<INSTALL_INTERFACE:include>"
)
if(BUILD_SHARED_LIBS AND WIN32)
    target_compile_definitions(miniz PRIVATE MINIZ_EXPORT=__declspec(dllexport))
endif()

install(TARGETS miniz
    ARCHIVE DESTINATION lib
    LIBRARY DESTINATION lib
    RUNTIME DESTINATION bin
)
install(FILES miniz.h DESTINATION include)
