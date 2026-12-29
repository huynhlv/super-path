import logging
import time
from typing import Any

from django.core.management.base import BaseCommand, CommandParser
from django.db import OperationalError, close_old_connections

from su_statements.services.worker import claim_next_import, fail_stale_imports, process_import

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Extract uploaded statements. Runs until stopped; several can run at once.'

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument('--once', action='store_true', help='Stop when the queue is empty')
        parser.add_argument('--interval', type=float, default=1.0, help='Seconds between checks')

    def handle(self, *args: Any, **options: Any) -> None:
        while True:
            try:
                found = self.work()
            except OperationalError:
                if options['once']:
                    raise
                logger.error('The database is unavailable; trying again')
                found = False
            if not found:
                if options['once']:
                    return
                time.sleep(options['interval'])
            if not options['once']:
                close_old_connections()

    def work(self) -> bool:
        fail_stale_imports()
        item = claim_next_import()
        if item is None:
            return False
        process_import(item)
        return True
