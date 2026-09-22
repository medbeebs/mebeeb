from time import perf_counter


class Timed:
    """Context manager based timing solution

    Returns Timed object with `time` field in ms
    """

    def __enter__(self):
        self._start = perf_counter()
        return self

    def __exit__(self, exc_type, exc, tb):
        self.time = round((perf_counter() - self._start) * 1000)
