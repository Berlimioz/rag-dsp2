class LLMError(Exception):
    def http_exception_params(self):
        return {
            'status_code': self.http_code(),
            'detail': 'Internal server error'
        }
    def http_code(self): return 500

class LLMTimeout(LLMError):
    def http_code(self): return 504

class LLMRateLimited(LLMError):
    def __init__(self, message, retry_after):
        super().__init__(message)
        self.retry_after = retry_after

    def http_exception_params(self):
        params = {'status_code': self.http_code(), 'detail': 'Internal server error'}
        if(self.retry_after is not None): params['headers'] = {"Retry-After": str(self.retry_after)}
        return params

    def http_code(self): return 429

class LLMUnavailable(LLMError):
    def http_code(self): return 502
