.PHONY: test python-test c-test clean

test: python-test c-test

python-test:
	python3 -m unittest discover -s tools/kernel-inspector -v
	python3 -m unittest discover -s memory -p 'test_*.py' -v

c-test:
	cmake -S compatibility -B build/compatibility -DCMAKE_BUILD_TYPE=Release
	cmake --build build/compatibility --parallel
	ctest --test-dir build/compatibility --output-on-failure

clean:
	rm -rf build
