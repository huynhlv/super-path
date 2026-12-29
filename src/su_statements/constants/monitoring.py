from .imports import ImportStatus

PAGE_SIZE = 25

# The statuses each list view shows.
VIEWS: dict[str, tuple[str, ...]] = {
    'all': tuple(ImportStatus.values),
    'failed': (ImportStatus.FAILED,),
    'incomplete': (ImportStatus.QUEUED, ImportStatus.PROCESSING, ImportStatus.REVIEW_REQUIRED),
    'confirmed': (ImportStatus.CONFIRMED,),
    'discarded': (ImportStatus.DISCARDED,),
}
