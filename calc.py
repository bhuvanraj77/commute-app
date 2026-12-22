from decimal import Decimal, ROUND_HALF_UP


WORKING_WEEKS = 48
REPORTING_PERIOD = "2026-27"


def calculate_emissions(
    one_way_km,
    days_per_week,
    occupants,
    kg_per_km,
    basis
):
    # Validate inputs
    distance = Decimal(str(one_way_km))

    if not distance.is_finite() or not 0 < distance <= 150:
        raise ValueError("Distance must be between 0 and 150 km.")

    if not 1 <= days_per_week <= 7:
        raise ValueError("Commuting days must be between 1 and 7.")

    if not 1 <= occupants <= 7:
        raise ValueError("Occupants must be between 1 and 7.")

    if basis not in ("vehicle", "passenger", "zero", "none"):
        raise ValueError("Invalid emission factor basis.")

    # Calculate weekly travel distance
    weekly_distance = distance * 2 * days_per_week

    # Unlisted transport requires manual review
    if basis == "none":
        return {
            "weekly_kg": None,
            "annual_kg": None,
            "status": "needs_review"
        }

    # Validate the database emission factor
    if kg_per_km is None:
        raise ValueError("Emission factor is missing.")

    factor = Decimal(str(kg_per_km))

    if not factor.is_finite() or factor < 0:
        raise ValueError("Invalid emission factor.")

    if basis == "zero" and factor != 0:
        raise ValueError("Zero basis requires a zero factor.")

    # Calculate weekly emissions
    weekly_kg = weekly_distance * factor

    # Divide only for vehicle-based factors
    if basis == "vehicle":
        weekly_kg = weekly_kg / occupants

    # Calculate annual emissions
    annual_kg = weekly_kg * WORKING_WEEKS

    # Round final results to three decimal places
    precision = Decimal("0.001")

    return {
        "weekly_kg": float(
            weekly_kg.quantize(
                precision, rounding=ROUND_HALF_UP
            )
        ),
        "annual_kg": float(
            annual_kg.quantize(
                precision, rounding=ROUND_HALF_UP
            )
        ),
        "status": "submitted"
    }
