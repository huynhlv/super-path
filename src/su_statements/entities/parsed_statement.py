from dataclasses import dataclass

from .statement_values import ExtractedValues, StatementValues


@dataclass(frozen=True)
class ParsedStatement:
    extracted: ExtractedValues
    normalised: StatementValues

    @property
    def is_statement(self) -> bool:
        """Whether enough was recognised for a review to be worthwhile."""
        return self.normalised['closing_balance_cents'] is not None or (
            self.normalised['period_start'] is not None and bool(self.normalised['transactions'])
        )
