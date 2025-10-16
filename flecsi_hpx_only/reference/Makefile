CXX = g++
CXXFLAGS ?= -O3 -std=c++17 -Wall -Wextra
all: poisson_serial_reference
poisson_serial_reference: poisson_reference.cpp
	$(CXX) $(CXXFLAGS) $< -o $@
clean:
	rm -f poisson_serial_reference
.PHONY: all clean
