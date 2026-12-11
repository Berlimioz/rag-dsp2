class ServiceError(Exception):
    def http_exception_params(self):
        return {"status_code": self.http_code(), "detail": self.detail()}

    def http_code(self):
        return 500

    def detail(self):
        return "Internal server error"


class LLMTimeout(ServiceError):
    def http_code(self):
        return 504


class LLMRateLimited(ServiceError):
    def __init__(self, message, retry_after):
        super().__init__(message)
        self.retry_after = retry_after

    def http_exception_params(self):
        params = {"status_code": self.http_code(), "detail": "Internal server error"}
        if self.retry_after is not None:
            params["headers"] = {"Retry-After": str(self.retry_after)}
        return params

    def http_code(self):
        return 429


class LLMUnavailable(ServiceError):
    def http_code(self):
        return 502


class ConversationNotFound(ServiceError):
    def http_code(self):
        return 404

    def detail(self):
        return "Conversation not found"
