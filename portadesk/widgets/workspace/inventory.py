"""Pure metadata helpers. No PDF parsing or per-document widgets."""

def select_modules(modules, folder=None, recursive=True):
    return [m for m in modules if not m.external and (folder is None or
            (m.path.is_relative_to(folder) if recursive else m.path.parent == folder))]

def summarise(modules):
    return len(modules), sum(m.size for m in modules)

def format_size(size):
    value = float(size)
    for unit in ('B', 'KiB', 'MiB', 'GiB', 'TiB'):
        if value < 1024 or unit == 'TiB':
            return f'{value:,.0f} {unit}' if unit == 'B' else f'{value:,.1f} {unit}'
        value /= 1024


DASHBOARD_LAYOUTS = (('summary', 'Summary Only'), ('table', 'Document Table'),
                     ('combined', 'Summary + Document Table'))
FOLDER_LAYOUTS = (('table', 'Document Table'),)

def normalise_layout(mode, *, folder=False):
    choices = FOLDER_LAYOUTS if folder else DASHBOARD_LAYOUTS
    return mode if any(mode == key for key, _ in choices) else ('table' if folder else 'combined')

def has_table(mode):
    return mode in ('table', 'combined')


# One source of truth for the dropdown, header indicator and metadata ordering.
HEADER_SORT_MODES = (("title_az", "title_za"), ("folder_az", "folder_za"),
                     ("size_asc", "size_desc"), ("modified_asc", "modified"))
TABLE_SORT_MODES = frozenset(mode for pair in HEADER_SORT_MODES for mode in pair) | {"created"}

def normalise_sort(mode):
    return mode if isinstance(mode, str) and mode in TABLE_SORT_MODES else "modified"

def header_sort_mode(column, current):
    asc, desc = HEADER_SORT_MODES[column]
    return desc if current == asc else asc

def sort_documents(modules, mode):
    mode = normalise_sort(mode)
    if mode == "created":
        key, reverse = lambda m: m.created, True
    else:
        col, direction = next((i, pair.index(mode)) for i, pair in enumerate(HEADER_SORT_MODES) if mode in pair)
        key = (lambda m: m.filename.casefold(), lambda m: (m.folder or ".").casefold(),
               lambda m: m.size, lambda m: m.modified)[col]
        reverse = bool(direction)
    # Stable tie order, independent of scanner/repository insertion order.
    rows = sorted(modules, key=lambda m: (str(m.path).casefold(), str(m.path)))
    return sorted(rows, key=key, reverse=reverse)
