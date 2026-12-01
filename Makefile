#
# @file Makefile
# @brief Build and clean the matrix memory-access benchmark.
#
# Run make to build the program and make clean to remove the executable.
#

# @brief C++ compiler used to build the program.
CXX = c++

# @brief Enable C++11, optimization, and common compiler warnings.
CXXFLAGS = -std=c++11 -O2 -Wall -Wextra -Wpedantic

# @brief Optional link libraries; use LDLIBS=-lrt on systems that require it.
LDLIBS =

# @brief Declare targets that do not represent output files.
.PHONY: all clean

# @brief Build the matrix executable by default.
all: matrix

#
# @brief Compile matrix.cpp into the matrix executable.
#
# $@ refers to the target, and $< refers to its first prerequisite.
#
matrix: matrix.cpp
	$(CXX) $(CXXFLAGS) -o $@ $< $(LDLIBS)

# @brief Remove the compiled executable.
clean:
	$(RM) matrix
