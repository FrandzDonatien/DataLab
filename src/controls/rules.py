
from decimal import Decimal


def classify_status(
    aaa_volume,
    billing_volume,
    aaa_record_count,
    billing_record_count,
    tolerance_mb=1
):
    tolerance = Decimal(str(tolerance_mb))

    if tolerance < 0:
        raise ValueError("Tolerance must be greater than or equal to zero")

    # Absence d'une source
    if aaa_volume is None:
        return "AAA_ABSENT"

    if billing_volume is None:
        return "BILLING_ABSENT"

    # Détection des doublons
    if aaa_record_count > 1 or billing_record_count > 1:
        return "DUPLICATE"

    # Comparaison des volumes
    difference = abs(
        Decimal(str(aaa_volume)) - Decimal(str(billing_volume))
    )

    if difference > tolerance:
        return "VOLUME_MISMATCH"

    return "CONFORM"



def classify_severity(status, volume_difference_mb):
    """
    Classifie la criticité d'une anomalie AAA vs Billing.
    """

    if status == "CONFORM":
        return "NONE"

    if status in ("AAA_ABSENT", "BILLING_ABSENT"):
        return "CRITICAL"

    if status == "DUPLICATE":
        return "HIGH"

    if status == "VOLUME_MISMATCH":
        difference = abs(Decimal(str(volume_difference_mb)))

        if difference <= Decimal("10"):
            return "LOW"

        if difference <= Decimal("100"):
            return "MEDIUM"

        return "CRITICAL"

    return "MEDIUM"