# tests/

Software tests for code in `src/`. Run with `.venv/bin/python -m unittest discover -s tests -t .`

This directory is for conventional unit and integration tests of the implementation, such as parsers and deterministic policy evaluation.

Experimental test cases used to evaluate review behavior (positive, negative, boundary, semantic, ambiguity, regression, adversarial) belong in `evaluations/`, where each case records its expected outcome before it is run.
