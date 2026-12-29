"""Australian superannuation settings the projection relies on.

Published by the ATO for 2026-27. Review them every 1 July:
https://www.ato.gov.au/tax-rates-and-codes/key-superannuation-rates-and-thresholds
"""
from decimal import Decimal

FINANCIAL_YEAR = '2026-27'
SUPER_GUARANTEE_PERCENT = Decimal('12.00')
CONTRIBUTIONS_TAX_PERCENT = Decimal('15.00')
CONCESSIONAL_CAP_CENTS = 32_500_00
PRESERVATION_AGE = 60
