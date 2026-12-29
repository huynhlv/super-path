from django.test import SimpleTestCase

from su_statements.services.parser import parse_day, parse_money, parse_statement

from .pdfs import CLEAN, UNCLEAR


class ValueTests(SimpleTestCase):
    def test_money_becomes_signed_cents(self) -> None:
        for raw, cents in {
            '$1,234.56': 123456, '0.29': 29, '-$185.00': -18500, '$-185.00': -18500,
            '($185.00)': -18500, '1,234': None,
        }.items():
            with self.subTest(raw=raw):
                self.assertEqual(parse_money(raw), cents)

    def test_dates_are_day_first_and_must_exist(self) -> None:
        for raw, day in {
            '3/4/2025': '2025-04-03', '1 Sept 2025': '2025-09-01', '30 June 2025': '2025-06-30',
            '2025-12-31': '2025-12-31', '31/02/2025': None,
        }.items():
            with self.subTest(raw=raw):
                self.assertEqual(parse_day(raw), day)


class StatementTests(SimpleTestCase):
    def test_clean_statement(self) -> None:
        parsed = parse_statement('\n'.join(CLEAN))

        values = parsed.normalised
        self.assertEqual(values['fund_name'], 'Synthetic Super Fund')
        self.assertEqual((values['period_start'], values['period_end']), ('2025-07-01', '2025-12-31'))
        self.assertEqual(values['opening_balance_cents'], 12875000)
        self.assertEqual(values['closing_balance_cents'], 13977545)
        self.assertEqual(values['fees_cents'], -18500)
        self.assertEqual(len(values['transactions']), 10)
        self.assertEqual(values['transactions'][0], {
            'date': '2025-07-31', 'category': 'employer_contribution',
            'description': 'July', 'amount_cents': 130000,
        })
        self.assertEqual(values['transactions'][8]['amount_cents'], -18500)
        self.assertEqual(parsed.extracted['fields']['fees_cents'], {
            'raw': '$185.00', 'confidence': 'high', 'warnings': [], 'candidates': ['$185.00'],
        })

    def test_doubtful_values_are_flagged_and_missing_ones_stay_empty(self) -> None:
        parsed = parse_statement('\n'.join(UNCLEAR))

        fields, values = parsed.extracted['fields'], parsed.normalised
        self.assertEqual(fields['closing_balance_cents']['warnings'], ['ambiguous'])
        self.assertEqual(
            fields['closing_balance_cents']['candidates'], ['$141,767.75', '$141,872.75'])
        self.assertEqual(fields['insurance_cents']['warnings'], ['missing'])
        self.assertIsNone(values['insurance_cents'])
        self.assertEqual(fields['fund_name']['confidence'], 'medium')
        # Signs are printed in this statement, so they are kept.
        self.assertEqual(values['fees_cents'], -9250)
        self.assertEqual(values['investment_earnings_cents'], -41020)
        self.assertIsNone(values['transactions'][4]['category'])
        self.assertEqual(parsed.extracted['transactions'][4]['warnings'], ['unclear_category'])
        self.assertEqual(parsed.extracted['unread_rows'], ['30 Jun 2026 Adjustment pending'])

    def test_running_balance_is_not_taken_silently(self) -> None:
        parsed = parse_statement('31/07/2025 Employer contribution $100.00 $900.00')

        self.assertEqual(parsed.normalised['transactions'][0]['amount_cents'], 10000)
        self.assertEqual(parsed.extracted['transactions'][0]['warnings'], ['several_amounts'])

    def test_repeated_header_is_not_ambiguous(self) -> None:
        parsed = parse_statement('Closing balance $5.00\nClosing balance: $5.00')

        self.assertEqual(parsed.extracted['fields']['closing_balance_cents']['warnings'], [])

    def test_amount_too_large_to_store_is_left_empty(self) -> None:
        parsed = parse_statement('Fees $99,999,999,999.00\n1/7/2025 Fee $99,999,999,999.00')

        self.assertIsNone(parsed.normalised['fees_cents'])
        self.assertIsNone(parsed.normalised['transactions'][0]['amount_cents'])

    def test_other_text_is_not_a_statement(self) -> None:
        self.assertFalse(parse_statement('Invoice\nTotal $20.00').is_statement)
