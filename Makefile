CXXFLAGS ?= -O3 -std=c++17
PYTHON ?= python3
.PHONY: data test
data:
	mkdir -p build
	$(CXX) $(CXXFLAGS) tools/solver.cpp -o build/bear
	cd build && ./bear
	cd build && mkdir -p site && $(PYTHON) ../tools/pack.py
	cp build/site/bear.bin site/
	$(CXX) $(CXXFLAGS) tools/kpk.cpp -o build/kpk
	./build/kpk
test:
	$(PYTHON) -m unittest discover -s tests
