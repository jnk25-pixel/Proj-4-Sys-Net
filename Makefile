# Use a C++11 compiler, optimize the benchmark, and enable common warnings.
CXX = c++
CXXFLAGS = -std=c++11 -O2 -Wall -Wextra -Wpedantic
# Extra libraries can be supplied when needed (for example, make LDLIBS=-lrt).
LDLIBS =

# These names are commands rather than files produced by the build.
.PHONY: all clean

# Running make with no arguments builds the matrix executable.
all: matrix

# Rebuild matrix whenever matrix.cpp changes. $@ is the target and $< is
# its first prerequisite, matrix.cpp.
matrix: matrix.cpp
	$(CXX) $(CXXFLAGS) -o $@ $< $(LDLIBS)

# Remove the compiled executable; leave the source and reports intact.
clean:
	$(RM) matrix
