
import pytest

from src.controls.rules import classify_status


def test_conform():
    assert classify_status(
        500, 500, 1, 1, 1
    ) == "CONFORM"


def test_aaa_absent():
    assert classify_status(
        None, 500, 0, 1, 1
    ) == "AAA_ABSENT"


def test_billing_absent():
    assert classify_status(
        500, None, 1, 0, 1
    ) == "BILLING_ABSENT"


def test_aaa_duplicate():
    assert classify_status(
        500, 500, 2, 1, 1
    ) == "DUPLICATE"


def test_billing_duplicate():
    assert classify_status(
        500, 500, 1, 2, 1
    ) == "DUPLICATE"


def test_volume_difference_within_tolerance():
    assert classify_status(
        500, 500.5, 1, 1, 1
    ) == "CONFORM"


def test_volume_difference_equal_to_tolerance():
    assert classify_status(
        500, 501, 1, 1, 1
    ) == "CONFORM"


def test_volume_difference_above_tolerance():
    assert classify_status(
        500, 502, 1, 1, 1
    ) == "VOLUME_MISMATCH"


def test_zero_tolerance():
    assert classify_status(
        500, 500.1, 1, 1, 0
    ) == "VOLUME_MISMATCH"


def test_negative_tolerance():
    with pytest.raises(ValueError):
        classify_status(
            500, 500, 1, 1, -1
        )
