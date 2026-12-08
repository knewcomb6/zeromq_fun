cmake_minimum_required(VERSION 3.16)
project(zeromq_fun_cpp LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
  set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type" FORCE)
endif()

include(FetchContent)

# --- libzmq ------------------------------------------------------------------
# Built from source as a static library, so no system package (or sudo) is
# needed. 4.3.5 is the same libzmq version the Python side (pyzmq 27.3.0) uses.
#
# These are libzmq's own option() names. They are set as cache entries (not
# FORCE'd) so a -D on the command line still wins.
set(BUILD_SHARED   OFF CACHE BOOL "libzmq: build shared library")
set(BUILD_STATIC   ON  CACHE BOOL "libzmq: build static library")
set(BUILD_TESTS    OFF CACHE BOOL "libzmq: build its test suite")
set(WITH_PERF_TOOL OFF CACHE BOOL "libzmq: perf tools (need the shared lib)")
set(WITH_DOCS      OFF CACHE BOOL "libzmq: build html docs")
set(ENABLE_CPACK   OFF CACHE BOOL "libzmq: cpack rules")
# Default is ON whenever the top-level source dir has a .git directory.
set(ENABLE_DRAFTS  OFF CACHE BOOL "libzmq: draft APIs")
set(WITH_LIBBSD    OFF CACHE BOOL "libzmq: use libbsd for strlcpy")
set(WITH_LIBSODIUM OFF CACHE BOOL "libzmq: use libsodium")

FetchContent_Declare(libzmq
  URL      https://github.com/zeromq/libzmq/releases/download/v4.3.5/zeromq-4.3.5.tar.gz
  URL_HASH SHA256=6653ef5910f17954861fe72332e68b03ca6e4d9c7160eb3a8de5a5a913bfab43
)
FetchContent_MakeAvailable(libzmq)

# --- cppzmq ------------------------------------------------------------------
# Header-only C++ binding. Only zmq.hpp is needed; cppzmq's own CMake project
# is skipped on purpose, since it goes looking for an installed libzmq.
set(CPPZMQ_INCLUDE_DIR ${CMAKE_BINARY_DIR}/_deps/cppzmq/include)
file(DOWNLOAD
  https://raw.githubusercontent.com/zeromq/cppzmq/v4.10.0/zmq.hpp
  ${CPPZMQ_INCLUDE_DIR}/zmq.hpp
  EXPECTED_HASH SHA256=1f8b641161dcf12641ae4951c2c49552de425be88d66c988ec5e85046f1320f6
  TLS_VERIFY ON
)
add_library(cppzmq INTERFACE)
target_include_directories(cppzmq SYSTEM INTERFACE ${CPPZMQ_INCLUDE_DIR})
target_link_libraries(cppzmq INTERFACE libzmq-static)

# --- examples ----------------------------------------------------------------
add_executable(hello_client hello_client.cpp)
target_link_libraries(hello_client PRIVATE cppzmq)
target_compile_options(hello_client PRIVATE -Wall -Wextra -Wpedantic)
