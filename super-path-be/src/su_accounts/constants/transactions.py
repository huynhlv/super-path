from django.db import models
from django.utils.translation import gettext_lazy as _


class TransactionCategory(models.TextChoices):
    EMPLOYER_CONTRIBUTION = 'employer_contribution', _('Employer contribution')
    EMPLOYEE_CONTRIBUTION = 'employee_contribution', _('Employee contribution')
    INVESTMENT_EARNING = 'investment_earning', _('Investment earning')
    FEE = 'fee', _('Fee')
    INSURANCE = 'insurance', _('Insurance premium')


# The total each category adds up to.
TOTAL_CATEGORIES: dict[str, str] = {
    'employer_contributions_cents': TransactionCategory.EMPLOYER_CONTRIBUTION.value,
    'employee_contributions_cents': TransactionCategory.EMPLOYEE_CONTRIBUTION.value,
    'investment_earnings_cents': TransactionCategory.INVESTMENT_EARNING.value,
    'fees_cents': TransactionCategory.FEE.value,
    'insurance_cents': TransactionCategory.INSURANCE.value,
}
