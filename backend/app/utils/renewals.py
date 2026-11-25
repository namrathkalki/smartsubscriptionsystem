from datetime import timedelta
from decimal import Decimal

from app.models.subscription import BillingCycle

CYCLE_MONTHS = {
    BillingCycle.WEEKLY: Decimal("0.25"),
    BillingCycle.MONTHLY: Decimal("1"),
    BillingCycle.QUARTERLY: Decimal("3"),
    BillingCycle.HALF_YEARLY: Decimal("6"),
    BillingCycle.YEARLY: Decimal("12"),
}

CYCLE_DELTAS = {
    BillingCycle.WEEKLY: timedelta(weeks=1),
    BillingCycle.MONTHLY: None,  # handled by month arithmetic
    BillingCycle.QUARTERLY: None,
    BillingCycle.HALF_YEARLY: None,
    BillingCycle.YEARLY: None,
}


def next_renewal(start_or_current: "date", cycle: BillingCycle, after: "date") -> "date":
    """Return the first renewal date strictly after `after`, based on the cycle."""
    from datetime import date

    if cycle == BillingCycle.WEEKLY:
        delta = CYCLE_DELTAS[BillingCycle.WEEKLY]
        candidate = start_or_current
        while candidate <= after:
            candidate += delta
        return candidate

    months = int(CYCLE_MONTHS[cycle])
    year = start_or_current.year + (start_or_current.month - 1 + months) // 12
    month = (start_or_current.month - 1 + months) % 12 + 1
    day = min(start_or_current.day, _days_in_month(year, month))
    candidate = date(year, month, day)
    while candidate <= after:
        total = candidate.year * 12 + candidate.month - 1 + months
        y = total // 12
        m = total % 12 + 1
        candidate = date(y, m, min(start_or_current.day, _days_in_month(y, m)))
    return candidate


def _days_in_month(year: int, month: int) -> int:
    import calendar

    return calendar.monthrange(year, month)[1]
