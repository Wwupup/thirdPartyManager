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

# Feature switch driven by the build wizard (scripts/wizard/miniz-3.1.1.yaml).
# miniz is designed to be "tuned and trimmed down by defines" (readme.md).
option(MINIZ_NO_ARCHIVE_APIS "Drop the mz_zip_* archive API to shrink the library" OFF)
if(MINIZ_NO_ARCHIVE_APIS)
    # PUBLIC, because the macro changes what miniz.h declares: every consumer has
    # to compile with the same definition. No CMake package is exported here, so
    # out-of-tree consumers must set it themselves (see docs/miniz-3.1.1-build.md).
    target_compile_definitions(miniz PUBLIC MINIZ_NO_ARCHIVE_APIS)
endif()

install(TARGETS miniz
    ARCHIVE DESTINATION lib
    LIBRARY DESTINATION lib
    RUNTIME DESTINATION bin
)
install(FILES miniz.h DESTINATION include)
