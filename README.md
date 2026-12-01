# Project 4: Memory Management

## Build and run

Run `make`, then `./matrix`. The program prints the average time in seconds
per full matrix pass for each of the four operations, each measured over ten
passes. `make clean` removes the executable. A C++11 compiler and a POSIX
implementation of `clock_gettime` are required. For older Linux systems that
require librt, build with `make LDLIBS=-lrt`.

The program uses a global 20,480 x 4,096 character matrix (80 MiB), aligned
to a 4,096-byte boundary. Volatile matrix accesses prevent the compiler from
removing the individual reads and writes, including with optimization enabled.
The first write also includes first-touch memory costs. Different operating
systems may use pages larger than 4,096 bytes; record the target system's page
size and other relevant conditions when interpreting benchmark results.

## Reports and submission

- `reportExperiment.pdf` documents a measured run, chart, interpretation, and
  limitations. `benchmark-results.txt` preserves the output and test setup.
- `reportPF.pdf` explains the theoretical 4 KiB page-fault calculation, its
  assumptions, and the LRU trace.
- Submit `matrix.cpp`, `Makefile`, `reportExperiment.pdf`, and `reportPF.pdf`
  as individual files according to the course instructions. The reports describe
  the recorded Mac run; repeat the experiment and update the report if a
  particular test system is required.

The reports can be regenerated with `python3 reports/generate_reports.py` when
ReportLab is installed. The script contains the recorded timings and narrative;
update both when using new measurements. `functions.cpp` is an unused legacy
fragment; the build uses the self-contained `matrix.cpp` only.
