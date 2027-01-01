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

firmware-audit:
	@test -n "$(BASE_IPSW)" -a -n "$(DONOR_IPSW)" || (echo "Set BASE_IPSW and DONOR_IPSW"; exit 2)
	python3 tools/ipsw_audit.py --base "$(BASE_IPSW)" --donor "$(DONOR_IPSW)" --json

firmware-intake:
	@test -n "$(BASE_IPSW)" -a -n "$(DONOR_IPSW)" -a -n "$(OUTPUT_DIR)" || (echo "Set BASE_IPSW, DONOR_IPSW and OUTPUT_DIR"; exit 2)
	bash tools/firmware-intake.sh "$(BASE_IPSW)" "$(DONOR_IPSW)" "$(OUTPUT_DIR)"

clean:
	rm -rf build
