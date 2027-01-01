.PHONY: test validate python-test c-test firmware-audit firmware-intake clean

test: validate python-test c-test

validate:
	python3 tools/validate_project.py

python-test:
	python3 -m unittest discover -s tools/kernel-inspector -v
	python3 -m unittest discover -s tools -p 'test_*.py' -v
	python3 -m unittest discover -s memory -p 'test_*.py' -v

c-test:
	cmake -S compatibility -B build/compatibility -DCMAKE_BUILD_TYPE=Release
	cmake --build build/compatibility --parallel
	ctest --test-dir build/compatibility --output-on-failure

clean:
	rm -rf build
