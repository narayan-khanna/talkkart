class AppException(Exception):
    def __init__(self, status_code: int, message: str, payload: dict):
        self.status_code = status_code
        self.message = message
        self.payload = payload
